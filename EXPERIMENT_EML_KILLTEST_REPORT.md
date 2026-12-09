# ExperimentEML Software Kill-Test Audit & Strategic Pivot Verdict (v2 — Post-Red-Team Correction)
*(Companion to `EML_CHIP_AUDIT_AND_PIVOT_REPORT.md` — Corrected After Dual-Partner Audit)*

**Date:** 2026-12-07
**Workspace:** `/home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML`
**Rule Enforced:** **"No Fake Multiply" + Zero Inflated Baselines** — every bug caught by the red-team audit has been fixed in code, re-run from scratch, and documented below.

---

## Executive Verdict (Corrected): What Actually Survived vs. What Was Overstated

Re-running Kill-Test B2 with **fair `T + T†` counting**, **layout-aware `Operator.from_circuit` fidelity**, **real compiled Pauli circuits (zero hardcoded numbers)**, and **real `pyzx==0.10.9` (`full_reduce` + `extract_circuit`)** + **Qiskit Symbolic Gate baselines** **overturned our earlier "3.56×–85× Survivor #1" headline**:

- **Quantum FT (`GateNet` + Pauli) TIES `Qiskit + PyZX` `20/20` (`18 T` vs `18 T`, `1.00×`) on 2-qubit Clifford+T** and **TIES `Qiskit-Symbolic + PyZX` `4/4` (`3T/7T/7T/7T`) on `QFT_2/CCZ/Toffoli/Fredkin`**! It ONLY beat Qiskit on raw-matrix `UnitaryGate` QSD (where QSD destroys discrete Clifford+T structure before Ross-Selinger runs).
- **Lean-4 `EML.MonotoneIntervals` (`10/10` exact `1.000×` on positive reals)** is mathematically sound (zero `sorry`), **but** only covers strictly positive reals (`x > 0`) with **no IEEE-754 floating-point rounding model** — it CANNOT certify sign-crossing ML activations like `GELU` on `[-6, 6]`.
- **Therefore, the #1 highest-signal product in `EML-based Products/` is a tightly scoped `eml-certify` (256-bit Arb continuum + exhaustive `bf16`/`fp16`/unary-`fp8` CI bug-catcher for real elementwise ML kernels — WITHOUT Lean/DO-178C bloat)**, while **Quantum FT synthesis is demoted to research-only** until a 3-qubit peephole ceiling test proves >10–25% T-reduction **on top of `PyZX` + `T-par`**.

---

## Corrected Kill-Test Scorecard (All 7 Tests)

| Kill-Test | Artifacts | Verified Corrected Numbers | Honest Verdict |
| :--- | :--- | :--- | :--- |
| **B2 (FINAL AUDITED). Fault-Tolerant Discrete Clifford+T T-Count** vs `qiskit==2.6.3` & **`pyzx==0.10.9`** | [killtest_b2_ft_tcount.py](experiments/killtest_b2_ft_tcount.py)<br>[killtest_b2_ft_tcount_summary.json](experiments/killtest_b2_ft_tcount_summary.json) | • **20 2q Clifford+T targets (Exact PTM optimum LB, FAIR `T+T†`, ALL `f=1.0000` via `Operator.from_circuit`):**<br>  – Numerically supported PTM lower bound (float64 `1e-6` check): **`18 T`** (`7×0T`, `8×1T`, `5×2T`)<br>  – EML `GateNet`: **`18 T`** (`9 T + 9 T†`, `20/20` at opt, **`2,475 ms`**)<br>  – `Qiskit + PyZX 0.10.9` (`full_reduce` + `extract_circuit`): **`18 T`** (`20/20` at opt, **`291 ms` — `8.5×` faster!**)<br>• **Suite 2 (Textbook Pauli Sanity Check — hand-picked bases, `assert f64 > 1-1e-9`):**<br>  – `QFT_2 / CCZ_3q / Toffoli_3q / Fredkin_3q`: EML **`3T / 7T / 7T / 7T`** (`f64=1.000000000`, `c128_fit=0.999999965..994`) ties `Qiskit-Symbolic + PyZX` **`3T / 7T / 7T / 7T`** (**`1.00×` TIE**).<br>• **Negative Regression Test (`QFT_3`):** `c128_fit = 0.99999986` $\to$ $\pi/8$ rounded `fid = 0.924542` (`7T`) — **FAILS as expected** (controlled-T needs $\pi/16$; excluded from all claims). | **PARKED (2q SATURATED AT OPTIMUM; TIES `PyZX` `1.00×` AND `8.5×` SLOWER)**<br>Zero further compute until a 2-hour published T-count desk check on Amy's suite shows `> 10%` headroom over `PyZX` (and note magic-state cultivation, Gidney et al. 2024, reduces per-T commercial urgency). |
| **D / D2. Lean-4 Monotone `eml` Intervals** | [MonotoneIntervals.lean](lean/EML/MonotoneIntervals.lean)<br>[killtest_d2_lean_fpbench_summary.json](experiments/killtest_d2_lean_fpbench_summary.json) | • `lake build EML.MonotoneIntervals`: PASS (`1896/1896`), zero `sorry`, standard axioms only (`emlR_mono_bounds` 8 lines + `RTree.evalIv_sound` 25 lines).<br>• **`10/10`** strictly-positive FPBench/ML/Physics benchmarks hit **`1.000×`** exact width.<br>• **Hard limits:** `2.000×` blowup on `add_pos` `LogSumExp`; `DOMAIN_BLOWUP` on sign-crossing `[-1, 1]`; **no IEEE-754 floating-point rounding model** (cannot certify `GELU` on `[-6, 6]`). | **NICHE MATH RESULT (NOT A `eml-certify` / GELU DEMO)**<br>Clean formal-methods artifact on strictly-positive reals, but keep it decoupled from `eml-certify`'s shipping FP/CI pitch. |
| **A / A2. Complex-EML Differentiable SR** vs `pykan==0.2.8` & `Real-GP` | [killtest_a_sr_summary.json](experiments/killtest_a_sr_summary.json)<br>[killtest_a2_ood_symbolic_summary.json](experiments/killtest_a2_ood_symbolic_summary.json) | • In-domain (`A2`, 12 eqs): Complex-EML `12/12` $\ge 0.99$ (`99.2s`).<br>• **2×–3× OOD extrapolation (`A2`):** Complex-EML **`0/12`** $\ge 0.95$, `pykan_spline` **`0/12`**, `pykan_symbolic` **`0/12`**, discrete **`Real-GP` `8/12`** (`21.7s`). | **KILLED** (continuous soft-DAG SR fails OOD). |
| **C. ZK-SNARK Halo2/Plonky3 LogUp Single-Table EML** | [killtest_c_zk_summary.json](experiments/killtest_c_zk_summary.json) | • Pure-EML (FakeMul): **`0.01×–0.04×`** (`25×–100×` slower).<br>• Hybrid 1-Table (`batch=1024`): `0.84×–1.01×` (tie/loss). | **KILLED** ("No Fake Multiply" confirmed). |

---

## Red-Team Audit Errata (Corrections to Earlier Six-Product Memo)

Every factual mismatch caught across the repo and earlier memo is recorded explicitly here:

1. **`killtest_b2_ft_tcount.py` `T†` Omission (FIXED — Primary Inflator):** Earlier code counted `T0`/`T1` only on GateNet while counting `t + tdg` on Qiskit, inflating EML's own result (`9 T` vs `18 T` actual). Fixed to count `T0`, `T1`, `Tdg0`, `Tdg1`; exact PTM lower-bound check confirms the 20-target 2q benchmark is **saturated at `18 T`** for BOTH `GateNet` (`2,475 ms`) and `Qiskit + PyZX` (`291 ms`). Raw-matrix Qiskit numbers dropped from scorecard.
2. **`killtest_b2_ft_tcount.py` Suite 2, `raw_fidelity`, `QFT_3`, & PyZX Scope (FIXED):** Suite 2 previously hardcoded `3, 7, 7, 7` T-counts; now compiled directly from `track3_pauli_raw.json` with `assert f64 > 1 - 1e-9` and explicitly labeled a textbook sanity check (hand-picked Pauli bases, NOT general black-box synthesis). `raw_fidelity` in `track3_pauli_raw.json` (and quoted in NISQ Kill-Test B) came from an untrustworthy `complex64` fit (even exceeding `1.0` on Fredkin at `1.0000019`); recomputed in `complex128` (`0.999999965..994`). Added `QFT_3` as an explicit negative regression test (`c128_fit=0.99999986` $\to$ $\pi/8$ rounded `fid=0.924542`, fails because controlled-T needs $\pi/16$). Fixed PyZX docstring (`full_reduce` + `extract_circuit` vs `basic_optimization`; does NOT run `teleport_reduce` or `T-par`) and replaced `999999` sentinel with hard `assert equiv`.
3. **Suite 3 Shor `U_a mod 15` Dropped (FIXED):** All 6 targets are trivial classical permutations (`SWAP`/`X` gates). Note also that in our prior run `a = 2, 8` failed `strict16` due to bit-ordering, NOT because they swapped `|0> <-> |15>` (which occurred on `a = 7, 11, 13`). Dropped from scorecard.
4. **`eml-fast-bilinear` Lean Proof Count & FPGA/ZK Caveats:** `lean/EML/BilinearKernels.lean` currently proves **11** bilinear kernels (`cmat2_21mult` and `quat_8mult` are NOT yet Lean-proved, though all 13 are C99/Verilog/R1CS checked). The `-62.5%` DSP reduction (`256 → 96`) is for `cl30_21mult` only; across the 4 Yosys-synthesized kernels, LUT count increased on all 4 and `sym3_matmul_18mult` increased DSPs (`96 → 108`). Also: existing kernels are mostly textbook decompositions (`3×3` in 23 = Laderman 1976, vs Makarov 1986's 22 commutative); ZK proofs are randomized (no "identical proof hash"); Plonky3/Halo2 cost models differ from R1CS; Jolt has no circuit kernels.
5. **`verify_all_products.py` Scope:** Covers **5** products and skips `eml-quant`.
6. **`eml-certify` Scope:** Lean `MonotoneIntervals` covers strictly positive reals only (no IEEE-754 rounding model), so it cannot certify `GELU` on `[-6, 6]`. Unary FP8 has only 256 inputs (trivial), whereas n-input Softmax is $256^n$ (intractable exhaustively). DO-178C tool qualification is completely separate from Triton kernels.
7. **`eml-integrators` MD Cost Math:** `EML-5S` requires **5 force calls per step**. Running at `2.5 fs` vs Verlet's `1.0 fs` (1 force call/step) uses `5 / 2.5 = 2×` MORE force evaluations per picosecond, NOT half! The real verified win is **quantum Trotter error (`8.84×` vs Suzuki-4 at equal 5 stages)** and **10D Gaussian HMC ESS**, not cheaper MD per picosecond.
8. **`eml-qec-scheduler` Dropout Distance:** Under `q24` dropout, the script removes 4 adjacent checks rather than synthesizing superstabilizers, so Stim graphlike distance drops from `d = 7` to `d_eff = 3` (staggered) / `2` (naive). Also, Google's LUCI framework already targets dropout healing, and the staggered ordering is standard Tomita–Svore / Fowler.
9. **`eml-quant` Metrics & Baselines:** Earlier summary paired `fp32` speed (`6.27M` opts/s) with `fp64` error (`1.0059e-9`, slightly above `1e-9`; `fp64` speed is `5.94M` opts/s). Heston has a closed-form / COS characteristic function, 0DTE IV has Jäckel's *Let's Be Rational*, and "sub-nanosecond calibration" is physically impossible.

---

## Revised Actionable Roadmap (Aligned With Dual-Partner Audit)

1. **🥇 #1 Priority — `eml-certify` Pre-Registered Real-Kernel Audit ([AUDIT_PROTOCOL_FROZEN.md](EML-based%20Products/eml-certify/AUDIT_PROTOCOL_FROZEN.md)):**
   - **Frozen protocol drafted and ready to commit BEFORE running any numbers.**
   - Tests against **BOTH** Baseline 1 (`torch.testing.assert_close` random) AND Baseline 2 (plain 20-line exhaustive `MPFR`/`Arb` loop), with single-rounded 256-bit Arb oracles, B1–B5 bug definitions, and `<= 60s/kernel/dtype` warm CI budget.
   - Starts with **Phase 0 (Blind Real-History Regression Gate)** before expanding to the **15-kernel deduplicated audit** (PyTorch CPU/Inductor/ROCm + vLLM + Liger + SGLang/FlashInfer/Unsloth, incl. backward & FP8 quantization).
2. **🥈 #2 (Zero-Compute Desk Check Only) — Quantum FT Published T-Counts (`10%` Single Threshold):**
   - Look up published T-counts on Amy's benchmark suite (`PyZX` vs `T-par` vs `TODD` vs `AlphaTensor-Quantum` vs `Quarl`). If best published SOTA is within `10%` of `PyZX`, kill the plugin permanently. Zero new compute unless justified externally.
3. **🥉 #3 (`eml-fast-bilinear`) — Literature Comparison & Real Prover Profile First:**
   - Do the literature comparison (incl. Makarov 1986 commutative 22-mult `3×3`) and profile a real prover to verify end-to-end bottleneck share **before** finishing the 2 missing Lean proofs (`cmat2_21mult`, `quat_8mult`).
4. **Parked:** `eml-integrators` (keep verified Trotter/HMC repo; drop MD cost-per-ps pitch), `eml-qec-scheduler` (keep as Stim audit repo), `eml-quant` (parked).
