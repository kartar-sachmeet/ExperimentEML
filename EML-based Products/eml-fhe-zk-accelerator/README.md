# EML-FHE-ZK Accelerator (`eml-fhe-zk-accelerator`)

**Encrypted Medical AI (Ring-LWE CKKS / BFV) & BN254 ZK-SNARK Multiplicative-Depth Accelerator**

Translates Lean 4–proved fast bilinear rank reductions (`lean/EML/BilinearKernels.lean`, `EML-based Products/eml-fast-bilinear/`) and 256-bit Arb Chebyshev activation enclosures (`EML-based Products/eml-certify/`) into an end-to-end **Encrypted Multi-Lead Spectral ECG Arrhythmia & Polygenic Risk Classifier** with both:
1. A genuine **Ring-LWE Approximate CKKS & Scale-Invariant BFV** homomorphic encryption engine over $\mathcal{R}_Q = \mathbb{Z}_Q[X]/(X^N+1)$ powered by exact `python-flint` modular polynomial arithmetic, ternary secret keys, hybrid key-switching relinearization, and modulus-chain rescaling.
2. An exact **BN254 Prime-Field R1CS Witness Compiler & Algebraic Verifier** ($A\mathbf{w} \circ B\mathbf{w} \equiv C\mathbf{w} \pmod p$ over $p = 21888242871839275222246405745257275088548364400416034343698204186575808495617$).
3. A standalone ANSI C99 header (`eml_fhe_kernels.h`) verified with `gcc -O2 -std=c99 -Wall -Wextra -Werror -Wpedantic`.

> **Round-2 cross-model audit (eml-claude-1, Claude family) — read §Round-2 below before quoting any number.** Five claims were falsified and fixed or narrowed: the logit can leave the certified domain, CKKS `add` silently mis-aligned scales, the R1CS output was not bound, the 8 → 5 depth saving is a Horner-baseline artifact, and the hardware projection over-stated limb/SRAM savings.

---

## Epistemic Trust Boundary (`TRUST_BOUNDARY.md`)

| Component | Epistemic Grade | Verification Basis | Scope / Caveats |
| :--- | :--- | :--- | :--- |
| `cl30_21mult`, `sym3_matmul_18mult`, `mat333_23mult` | **`PROVED_LEAN4`** | `lean/EML/BilinearKernels.lean` (`ring`, 0 `sorry`, standard axioms) | Universal over any commutative ring $R$ (cleared denominators). |
| `cmat2_21mult` (Complex 2×2, 32 → 21) | **`EXACT_BN254_R1CS_WITNESS_CHECK`** | Exact algebraic equality in $\mathbb{F}_p$ & CKKS tests | Karatsuba-over-Strassen bilinear schedule from `eml-fast-bilinear`. |
| Degree-7 Chebyshev EML-Sigmoid on $[-4, 4]$ | **`CERTIFIED_ARB_256B`** | 256-bit `flint.arb` over 512 sub-intervals: $\sup_{[-4,4]} \|P_7 - \sigma\| \le 6.498 \times 10^{-3}$ | Certified on $[-4, 4]$ only. The generator's input box does **not** keep logits inside (Arb bound 15.6, attained −9.78 → $P_7 = 103$); `encrypt_medical_batch(..., activation=...)` refuses out-of-domain batches client-side. |
| BN254 R1CS Classifier Proof Check | **`EXACT_BN254_R1CS_WITNESS_CHECK`** | Exact $A\mathbf{w} \circ B\mathbf{w} \equiv C\mathbf{w} \pmod p$, output bound to a public wire, exact $\mathbb{F}_p$ output match | Witness check only (no Groth16/PLONK prover). Inputs and model weights are private witnesses; nothing commits to the model. |
| Ring-LWE CKKS / BFV Engine | **`RING_LWE_CKKS_SIMULATION`** | Genuine `flint.fmpz_mod_poly` encryption, relin, rescaling, decryption | **Security note:** Toy ring dimensions $N \in \{256, 512\}$ are used for fast local unit tests and benchmarks; this chain's key-switching modulus is $\log_2(PQ) = 456$–$636$ bits, which needs $N \ge 32768$ for 128-bit security (HE Standard table), not $N \ge 8192$. |

---

## Measured Benchmark Results (`fhe_zk_report.json`)

### 1. Pipeline Breakdown (4 Bilinear Kernels + Degree-7 Chebyshev Sigmoid)

| Stage | Kernel / Schedule | Naive `ct_mul` / R1CS | EML `ct_mul` / R1CS | Reduction | Depth (Naive → EML) |
| :--- | :--- | ---: | ---: | ---: | ---: |
| Stage 1 (Spectral ECG) | `cmat2_21mult` | 32 | 21 | -34.38% | 1 → 1 |
| Stage 2 (VCG / Polygenic) | `cl30_21mult` (`PROVED_LEAN4`) | 64 | 21 | -67.19% | 1 → 1 |
| Stage 3 (Genomic Cov.) | `sym3_matmul_18mult` (`PROVED_LEAN4`) | 27 | 18 | -33.33% | 1 → 1 |
| Stage 4 (Fusion Head) | `mat333_23mult` (`PROVED_LEAN4`) | 27 | 23 | -14.81% | 1 → 1 |
| Stage 5 (Risk Activation) | Paterson–Stockmeyer vs Horner $P_7$ | 6 | 5 | -16.67% | 6 → 3 (a power-of-two monomial schedule is also 5 / depth 3) |
| **Total End-to-End** | **Encrypted Medical Risk Classifier** | **156** | **88** | **-43.59%** | **8 → 5 (-37.50%)** |

### 2. Real Ring-LWE CKKS & BN254 R1CS Measurements

| Metric | Naive Encrypted / ZK | EML-Accelerated | Gain |
| :--- | ---: | ---: | ---: |
| Ciphertext-Ciphertext Multiplications (`ct_mul`) | 156 | **88** | **-43.59%** |
| Multiplicative Depth | 8 (Horner) / 5 (pow2) | **5** | **-37.50% vs Horner, 0% vs pow2** |
| Required Ring-LWE Modulus $\log_2 Q$ | 312.0 bits | **222.0 bits** | **-90.0 bits (-28.85%)** |
| CKKS $N=256$ Wall-Clock Inference (16 SIMD patients) | 1873.2 ms (Horner) / 1319.1 ms (pow2) | **809.0 ms** | **2.32× vs Horner, 1.63× vs pow2** |
| CKKS $N=512$ Wall-Clock Inference (16 SIMD patients) | 3985.2 ms (Horner) / 2847.3 ms (pow2) | **1735.0 ms** | **2.30× vs Horner, 1.64× vs pow2** |
| Max Decrypted Error vs 256-bit Arb $P_7$ ($N=256 / 512$) | $< 10^{-5}$ | **$1.56 \times 10^{-6}$ / $1.73 \times 10^{-6}$** | **$< 10^{-4}$ verified** |
| Exact BN254 R1CS Constraints (incl. 1 public-output row) | 157 | **89** | **-43.31% (exact $\mathbb{F}_p$ match)** |
| C99 Header (`gcc -O2 -std=c99 -Wall -Wextra -Werror -Wpedantic`) | — | **Clean, 0 bit mismatches / 1216 cases** | Bit-exact only without FP contraction; `-ffast-math` is a compile error |

---

## Hardware Architecture Thesis (`hardware_profile.json`)

**Round-1 Proposal D: Electro-Optic / Photonic + NTT Wide-Word Modular Arithmetic Hybrid**, rewritten in Round 2 with per-number provenance (`MEASURED` / `DERIVED` / `UNCITED_ESTIMATE`).

- **E-O-E conversion hurts (unchanged):** 8–12 ENOB analog links cannot hold exact 64-bit RNS residues or BN254 carries, so photonic modular multipliers are rejected. The pJ/op figures are uncited estimates.
- **What EML measurably cuts:** key-switches per inference (155 → 88 against a competent baseline) and R1CS constraints (156 → 89, −42.95%). It does **not** cut the RNS limb count, keyset size or ring dimension against a competent baseline. With an assumed 14-level bootstrap, limbs go 23 → 20 against Horner (−13%), not 24 → 15 (−38%).
- **ZK prover:** the NTT domain goes 256 → 128 only because of power-of-two rounding. MSM size scales with witness wires, 211 → 143 (−32%), not "nearly 2×".
- **Optical key broadcast** targets evaluation-key bandwidth, independently of EML.

---

## Round-2 Cross-Model Adversarial Audit (eml-claude-1 → gemini-neon)

| ID | Attack (executable, `TestCrossModelAdversarialAudit`) | Before | After | Verdict |
| :--- | :--- | :--- | :--- | :--- |
| CA-1 | In-box inputs push the logit outside $[-4,4]$ | logit −9.78 → CKKS decrypts $P_7$ = 103.13 | Arb box bound reported; the client refuses to encrypt; certified shrink factor 0.6355 | FALSIFIED_AND_FIXED |
| CA-2 | `CKKSContext.add` with a non-integer scale ratio | `ct*0.3+ct` abs err 0.100, `ct*0.7+ct` 0.300 | `ValueError`; `linear_combo_plain` err 3.6e-6 | FALSIFIED_AND_FIXED |
| CA-3 | R1CS forgery: a foreign witness proves another output | accepted (no public statement) | output bound by $(\ell)\cdot 1 = w_{pub}$; rejected; 89 rows, each aux wire constrained once | FALSIFIED_AND_FIXED |
| CA-4 | C99 vs Python on negative / subnormal / huge / NaN inputs | strict: 0 mismatches; FMA: 369 / 1216 (≤2.6e-15); $P_7(-10)$ = 123.6 unflagged | `-Wpedantic` clean; `*_checked` clamp + status; `-ffast-math` → `#error` | SCOPE_NARROWED |
| CA-5 | Depth 8 → 5 vs a competent baseline | claimed −37.5% depth, −28.85% $\log_2 Q$ | 5 → 5 (0%), ct_mul 155 → 88 (−43.23%), 1.63× wall-clock | SCOPE_NARROWED |
| CA-6 | Hardware profile honesty | 24 → 15 limbs, ÷8 keyset, security sized on $Q$ | bootstrap-aware limbs, raw keyset, $\log_2(PQ)$ sizing, grades | FALSIFIED_AND_FIXED |

---

## Quick Start

```bash
# Run full Ring-LWE CKKS + BFV + BN254 R1CS + C99 gcc -Werror benchmark
.venv/bin/python "EML-based Products/eml-fhe-zk-accelerator/benchmark_fhe_zk.py"

# Run full pytest suite (21 tests, incl. Round-2 audit)
.venv/bin/python -m pytest -v "EML-based Products/eml-fhe-zk-accelerator/test_fhe_zk_accelerator.py"
```
