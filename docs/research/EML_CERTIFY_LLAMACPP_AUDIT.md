# eml-certify audit of upstream llama.cpp CPU kernels

**Upstream:** `ggml-org/llama.cpp` at `b95d4dc4cb72b8a12559b8a853e03345957bcd19` (audited 28 December 2026).
**Data:** [`EML_CERTIFY_LLAMACPP_AUDIT.json`](EML_CERTIFY_LLAMACPP_AUDIT.json). **Code:** `experiments/eml_certify_llamacpp/`.

## Result

- The ggml CPU kernels are numerically sound on ordinary inputs. All fp16 and bf16 conversions are exact, and activations, norms, softmax, RoPE variants and `vec_dot` pass.
- After Round 2 adversarial review ([`AUDIT_R2_LLAMACPP_GEMINI.md`](AUDIT_R2_LLAMACPP_GEMINI.md)), we confirm **5 reproducible defects** across 6 probed candidates: 1 medium (F2), 3 low (F1, F3, F6) and 1 very low (F5). Candidate **F4** (`ggml_norm` of a constant row) is **downgraded to `DOWNGRADED_NOT_A_BUG`** because it is standard IEEE-754 fp32 `sum/n` rounding at the discontinuous `var = 0` LayerNorm singularity (plain NumPy fp32 produces identical outputs and fails 4.5× more constants).
- **2 confirmed defects appear unreported**: **F1** (`CONFIRMED_PR_WORTHY_UNREPORTED` — `Q6_K`, `Q5_K` and `Q4_K` super-block fp16 scale underflow, affecting 32 recoverable super-blocks in real `Qwen3.5-9B` embeddings) and **F5** (`CONFIRMED_REAL_LOW_SEVERITY` — NaN-swallowing on `> 1e18` weights defeating `ggml_validate_row_data`). The other 3 already have open upstream work (`CONFIRMED_ALREADY_TRACKED`): F2 in PRs #21652 and #22571, F3 in PR #34819, F6 in issue #34497.
- The most serious defect, F2, is one that upstream already knows about. The most interesting unreported defect is F1: Q6_K turns blocks of small weights into zeros, and Q4_K/Q5_K turn them into constant negative offsets with 210–298% RMS error, although the formats can store them with about 2–9% error.
- **256-bit Arb found no defect that a `float64` reference misses.** All 5 confirmed defects (and all 6 probes) are ties (`arb_unique_findings = 0`).
- The 20-seed `randn` baseline misses F1, F2, F4 and F5. It flags F6 in 2 of 20 seeds. F3 depends on the criterion (see the table).
- **Upstream status (checked against `ggml-org/llama.cpp` `master` @ `8899c497` on 28 December 2026):** Filed non-duplicate issue **F1** ([ggml-org/llama.cpp#36124](https://github.com/ggml-org/llama.cpp/issues/36124)). **F2** (PRs `#21652`/`#22571`), **F3** (PR `#34819`), and **F6** (issue `#34497`) are already tracked upstream; **F5** is low severity (`> 1e18` corrupt checkpoints); **F4** is downgraded (`DOWNGRADED_NOT_A_BUG`). No maintainer has confirmed `#36124` yet.

## What was and was not run

- We compiled the unmodified `ggml` and `ggml-cpu` sources and called them through a small C harness. No kernel was reimplemented.
- Three builds: Release with AVX2, FMA and F16C (as llama.cpp builds it); Release for baseline x86-64; and Debug with upstream asserts on.
- fp16 and bf16 inputs are exhaustive (65,536 patterns each). fp32 activation inputs are the 120,056 finite values of those two grids. Narrowing was tested on every rounding midpoint, both neighbours, and 2 million random bit patterns.
- Quantizers were probed with 24 chosen block shapes and random blocks, not exhaustively.
- **Not run:** CUDA, Metal, Vulkan, ARM and AVX-512 code, and any whole model. Remarks about CUDA come from reading the source.
- ggml has no dequantizer for `q8_1`, so the harness supplies one. Only the `vec_dot` comparison uses it.

## Defects

Classes: B1 spurious NaN or Inf, B2 wrong value or silent erasure, B3 outside tolerance, B5 two paths disagree. "Random" counts how many of 20 `randn` seeds flag the defect.

| ID | Class | Severity | R2 Classification | Defect | Random | float64 | Upstream |
|---|---|---|---|---|---|---|---|
| F1 | B2 | low | `CONFIRMED_PR_WORTHY_UNREPORTED` | Q6_K, Q5_K and Q4_K lose or corrupt blocks of small weights that the format can hold | 0/20 | catches | appears unreported |
| F2 | B1/B5 | medium | `CONFIRMED_ALREADY_TRACKED` | Q4_1 and Q5_1 products become Inf or NaN for large activations | 0/20 | catches | tracked: PRs #21652, #22571 |
| F3 | B3 | low | `CONFIRMED_ALREADY_TRACKED` | `ggml_expm1` returns 0 for small nonzero inputs | 0/20 by NMSE 1e-7, 20/20 by `allclose` | catches | tracked: PR #34819 |
| F4 | not_a_bug | not_a_bug | `DOWNGRADED_NOT_A_BUG` | `ggml_norm` of a constant row can be nonzero (expected fp32 `sum/n` rounding) | 0/20 | catches | closed WONTFIX on CUDA (#30171) |
| F5 | B2/B5 | very low | `CONFIRMED_REAL_LOW_SEVERITY` | Q3_K (ref + imatrix) and Q6_K (ref) turn huge weights into zeros that pass validation | 0/20 | catches | appears unreported |
| F6 | B3 | low | `CONFIRMED_ALREADY_TRACKED` | RoPE angles drift at long positions | 2/20 | catches | tracked: issue #34497 |

Random inputs do catch F1, F2 and F6 in 20/20 seeds once they are scaled to the right range: weights × 1e-5, activations × 3e4, and positions up to 131071.

Paths below are relative to the llama.cpp root.

### F1: small weights in Q6_K, Q5_K and Q4_K

- **Where:** `ggml/src/ggml-quants.c:1911-1914` (Q6_K), `:1513-1514` (Q4_K), and `:1700-1701` (Q5_K, added in Round 2). The all-zero check at `:1904` uses `GROUP_MAX_EPS = 1e-15f`, far below the point where fp16 fails. The importance-matrix versions (`:2018` Q6_K, `:1610-1611` Q4_K, `:1819-1820` Q5_K) have the same problem.
- **Cause:** the block scale `d` is stored in fp16. Q6_K always divides by 128 to fill the 8-bit sub-scales, so `d` is about `max|w| / 4096`. Once `max|w|` is below about 1.22e-4, `d` rounds to 0 and all 256 weights become 0. In Q4_K (`max_scale / 63` where `max_scale ≈ range/15`) and Q5_K (`range/31`), `d` rounds to 0 while the offset `dmin` (`max_min / 63`, not divided by 15 or 31) survives, so each group of 32 weights collapses to the negative constant `-m1` (producing 210% rel RMS in Q4_K at `1e-5`, and 252% / 298% rel RMS in Q5_K at `2e-5` / `1e-5`).
- **Measured:** relative RMS error after a round trip, by the largest weight in the block:

| max abs weight | Q6_K upstream | Q6_K, same format, better scale | Q4_K upstream | Q4_K, same format, better scale | Q5_K upstream | Q2_K upstream |
|---|---|---|---|---|---|---|
| 1e-3 | 3.3% | not run | 8.5% | not run | 4.7% | 33% |
| 1e-4 | **100%** | 2.0% | 8.7% | 9.0% | 5.8% | 33% |
| 2e-5 | **100%** | not run | 14.2% | not run | **252%** | not run |
| 1e-5 | **100%** | 3.2% | **210%** | 9.1% | **298%** | 34% |
| 5e-6 | **100%** | 7.1% | **210%** | 9.1% | **209%** | 31% |

- **Why it is a bug and not a format limit:** the "better scale" columns are valid blocks that we encoded by hand and decoded with upstream's own dequantizer. They keep `d` at a nonzero fp16 value and use smaller integer sub-scales. Below 1.2e-4, the 6-bit type is worse than the 2-bit type.
- **Not detected:** `ggml_validate_row_data` (`:5603`) rejects only Inf and NaN, so it accepts these blocks.
- **Reach:** we scanned the weights of a few local checkpoints. In `Qwen3.5-9B` shard 1 (`model.language_model.embed_tokens.weight`), 48 of 10,305,536 super-blocks fall below 1.25e-4, all in 3 embedding rows: **32 super-blocks in rows 107517 (`max|w| = 1.39e-5`) and 233708 (`max|w| = 5.67e-5`) are genuinely recoverable** (`encode_q6_K` achieves 2.37% and 1.79% rel RMS vs upstream Q6_K's 100% erasure, while upstream Q4_K hits 123% and Q5_K hits 157% rel RMS on row 107517); the remaining 16 super-blocks (row 178519, `max|w| = 6.43e-8`) sit near the fp16 subnormal floor (`2^-24 = 5.96e-8`), where Q6_K, Q5_K, Q4_K, Q2_K and `encode_q6_K` all output zeros. Every other file scanned had none. We did not measure the effect on model output and expect it to be small.

### F2: activation sums in Q4_1 and Q5_1

- **Where:** `ggml/src/ggml-cpu/arch/x86/quants.c:452` stores the sum of 32 activations in fp16. It is used at `:968` (Q4_1) and `:1378` (Q5_1). The reference version is `ggml/src/ggml-quants.c:330`.
- **Measured:** a row of 2047 gives the correct product. A row of 2048 sums to 65536, which overflows fp16, and the product is `-inf`. The AVX2, baseline and generic C versions all do this. Q4_0, Q8_0 and the K-quants are finite on the same input.
- **Reach:** PR #21652 reports NaN perplexity on a real model with `ffn_down` in Q4_1. We did not reproduce that run.

### F3: `ggml_expm1`

- **Where:** `ggml/src/ggml-cpu/unary-ops.cpp:76-78` computes `expf(x) - 1.0f`. `op_elu` in the same file (`:23-25`) uses `expm1f`.
- **Measured:** every tested positive x below 2^-25 gives 0 (159,145 of 159,145). At x = 1e-7 the relative error is 19%.
- **Random tests:** the NMSE limit of 1e-7 from upstream's `test-backend-ops` misses it in all 20 seeds. A per-element `numpy.allclose` test catches it in all 20.

### F4: `ggml_norm` of a constant row (Downgraded in R2: `DOWNGRADED_NOT_A_BUG`)

- **Where:** `ggml/src/ggml-cpu/ops.cpp:4186-4188` and `:4198-4202`; the sum is rounded to fp32 in `ggml/src/ggml-cpu/vec.h:1694-1700`.
- **Cause:** `ggml_vec_sum_f32` accumulates the sum in `ggml_float` (`double`) and casts to fp32 before `ops.cpp:4188` divides by `ne00`. For non-power-of-two widths, the fp32 mean can differ from the constant by 1 ULP (`δ`), yielding `var = δ²` and `δ / sqrt(δ² + eps) → ±1` whenever `eps ≪ δ²`.
- **Why downgraded to not a bug:** This is standard IEEE-754 fp32 `sum(x)/n` rounding at the discontinuous `var = 0` LayerNorm singularity. Plain NumPy fp32 LayerNorm produces the **exact same** `0.019297` (`eps=1e-5`) and `0.999866` (`eps=1e-12`) on `768 × 1000.1f`, and exceeds `1e-3` on **4.5× more** random constants (`936/4,000` vs `208/4,000` at `eps=1e-5`; `2,186/4,000` vs `478/4,000` at `eps=1e-12`). PyTorch avoids it only because its CPU LayerNorm uses Welford/`double` mean reduction.
- **Upstream:** issue #30171 covered the much stricter CUDA all-NaN variant and was closed WONTFIX by maintainer `JohannesGaessler` for lack of a concrete use case (note that #30171 misstated that CPU always returns zeros).

### F5: huge weights in Q3_K and Q6_K

- **Where:** the `w*l*l` sums in `ggml/src/ggml-quants.c:675-677` and `:725-727`; the scale comparison at `:1896-1905`; the validator at `:5603`.
- **Cause:** the weighted sums overflow and the scale becomes NaN. `NaN > max` is false, so the block looks empty and is written as zeros.
- **Measured:** on our probe block, output is all zeros from about 1.0e18 (Q6_K) and 5.0e18 (Q3_K) up to 3.4e38, and the validator accepts it. Q2_K, Q4_K, Q5_K, Q4_0 and Q8_0 give non-finite values there, which the validator rejects. Q6_K with an importance matrix also gives non-finite values and is rejected, whereas Q3_K with an importance matrix (`quantize_row_q3_K_impl`, `:1378-1398`) still overflows `sumx2` and silently emits zeros that pass validation.
- **Reach:** only a corrupt or diverged checkpoint has such weights. The harm is that the check meant to catch it stays silent.

### F6: RoPE angle drift

- **Where:** `ggml/src/ggml-cpu/ops.cpp:6398-6407` multiplies the angle by `theta_scale` once per dimension pair, in fp32. `theta_scale` is computed at `:6562`.
- **Measured:** largest cos or sin error for 128 dimensions and base 10000:

| Position | ggml | Direct fp32 formula | float64 |
|---|---|---|---|
| 511 | 3.9e-5 | 1.8e-5 | 2e-14 |
| 32767 | 2.3e-3 | 1.7e-3 | 2e-12 |
| 131071 | 1.2e-2 | 4.2e-3 | 4e-12 |
| 1048576 | 9.1e-2 | 2.3e-2 | 4e-11 |

- **Not always worse:** with 64 dimensions the two fp32 methods are about equal, so part of this error is the normal limit of fp32.
- **Backends:** the CUDA source calls `powf` for each pair (`ggml/src/ggml-cuda/rope.cu:114`), so CPU and CUDA probably disagree at long context. We did not run CUDA.

## What passed

| Family | Checked | Result |
|---|---|---|
| A | fp16 and bf16 widening, all 65,536 patterns, and narrowing | 0 errors, both code paths, both Release builds |
| A | `tanh`, `elu`, `sigmoid`, `silu`, `gelu_quick`, `gelu_erf`, `exp`, `softplus` in fp32, fp16 and bf16 | No spurious NaN or Inf; within tolerance |
| A | `geglu`, `swiglu` and two GELU-gated variants | No spurious NaN or Inf; `geglu` in fp32 inherits the GELU table error |
| A | Order preserved by the 6 increasing functions on every fp16 and bf16 value | 0 violations |
| B | All-zero, negative-zero, constant and one-hot blocks | Correct in all 10 formats |
| B | `vec_dot`, 1,000 trials for each of 9 formats | AVX2 and generic C agree within 1.7e-7 of the product of the norms |
| B | `mul_mat`, including the repacked Q4_0 and Q4_K versions | All paths agree |
| C | `norm`, `rms_norm`, and `rms_norm` followed by a multiply | Error at most 3.6e-6, apart from F4 |
| C | Softmax with masks, ALiBi, scaling and logits up to ±3.4e38 | Error below 5e-8, no NaN |
| C | Softcap | Error at most 2.8e-6 |
| D | YaRN, linear scaling, attention factor and per-dimension factors, positions up to 1000 | Error at most 1.3e-4 |
| D | NeoX layout, fp16 and bf16 rotation, partial rotation | Match the fp32 standard layout exactly |

## Differences that are not bugs

- **GELU table and `gelu_erf` cutoff.** fp32 `gelu` is read from an fp16 table by design (`#define GGML_GELU_FP16`, `vec.h:46`). Its error reaches 9.73e-4, and 8,399 of 120,056 inputs fall outside PyTorch's default tolerance. `gelu_erf` switches from `1 + erff` to `erfcf` at `x < -5.5f` (`vec.h:1015`), leaving 56.9% relative error at `x = -5.5` (absolute error `5.95e-8`, well within `atol = 1e-5`).
- **fp16 scale limits.** Q4_0, Q5_0 and Q8_0 give 0 for very small blocks and Inf for very large ones (Q8_0: at or below 3.8e-6 and from about 8.4e6). The format has only one scale, so no encoder can fix this. The validator rejects the Inf case.
- **Rounding of halves.** The reference `q8_0` quantizer rounds halves away from zero and AVX2 rounds them to even. 50 of 200 blocks differ, with an error change of at most 4.1e-6.
- **All-masked softmax rows** give NaN, as in PyTorch.
- **Infinite inputs.** `silu`, `gelu_quick` and `gelu_erf` return NaN at `-inf`. `gelu` returns 0 in fp32 but NaN in fp16. We count only finite inputs.
- **Debug asserts.** `nearest_int` aborts a Debug build for Q2_K and Q4_K blocks at 1e-38, 1e9 and 1e20, and for Q8_K at 1e-38. Release builds are unaffected; related closed PR #29817 covered invalid rounding in `make_qkx3_quants` (imatrix path).
- **Constant-row `ggml_norm` (F4, downgraded).** Standard IEEE-754 fp32 `sum/n` rounding; matches NumPy fp32 (`0.0193` / `0.9999` on `768 × 1000.1f`).
- **Large positions.** Positions are converted to fp32, so 2^24 + 1 behaves like 2^24.

## What Arb added

- **No extra defects.** Both references flag all 6 findings, and they give the same verdict on every activation input.
- **Last-bit ties.** Rounded to the output format, the two references differ on 590 activation results: 128 bf16 inputs for each of 4 functions, and 78 fp32 `sigmoid` inputs. Arb decides these correctly, but none changes a verdict.
- **One proof over a whole interval.** ggml's AVX2 `exp` (`ggml/src/ggml-cpu/vec.h:1287`) uses a polynomial on |b| ≤ ln2/2. Arb proves its error is at most 1.13 ulp for every real b in that range, with fp32 rounding excluded. That fits within the 1.45 + 0.5 ulp total stated in the source, but does not prove that total. `float64` sampling cannot give such a proof.

This audit is not evidence that Arb finds more bugs than a careful `float64` test. Adversarial inputs found these bugs.

## Reproduce

```bash
.venv/bin/python experiments/eml_certify_llamacpp/build.py       # fetches the pinned commit if needed, builds in /tmp
.venv/bin/python experiments/eml_certify_llamacpp/run_audit.py   # rewrites the JSON, about one minute
.venv/bin/python -m unittest tests/test_eml_certify_llamacpp.py
for f in experiments/eml_certify_llamacpp/repros/f*.py; do .venv/bin/python "$f"; done
```

The JSON marks two things that `run_audit.py` does not recompute: the GitHub searches and the checkpoint scan. `scan_checkpoint.py` repeats the scan on any safetensors file.
