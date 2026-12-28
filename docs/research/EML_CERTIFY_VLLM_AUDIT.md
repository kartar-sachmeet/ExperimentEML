# eml-certify audit of upstream vLLM kernels

**Upstream:** `vllm-project/vllm` at `f07d2493da770a787c8caae8b927cd43bc2d03b6` (28 December 2026).
**Data:** [`EML_CERTIFY_VLLM_AUDIT.json`](EML_CERTIFY_VLLM_AUDIT.json). **Code:** `experiments/eml_certify_vllm/`.

## Result

- vLLM's main kernels are numerically sound. 11 of 13 activation configurations pass, and so do RMSNorm, GemmaRMSNorm, per-token and per-group FP8, and RoPE rotation.
- We found **8 reproducible edge-case discrepancies** (5 confirmed PR-worthy upstream defects: F1, F4, F5, F6, F7; 2 real low-severity fp16 overflow discrepancies: F2, F8; 1 downgraded intended HF-parity native-dtype rounding case: F3; see [`AUDIT_R2_TRACK2_GEMINI.md`](AUDIT_R2_TRACK2_GEMINI.md)). None is high severity, and none was shown to affect a served model.
- **256-bit Arb found no defect that a `float64` reference misses.** All 8 are ties. This is what the frozen protocol predicted.
- vLLM's usual style of test, one dtype on `randn` inputs, misses all 8. For F3 and F7, a random test with a different setup does catch them (see the table).
- **Upstream status (checked against `vllm-project/vllm` `main` @ `d9a012ef` on 28 December 2026):**
  - **Filed new non-duplicate issues:** **F7** ([vllm-project/vllm#78482](https://github.com/vllm-project/vllm/issues/78482)) and **F4** ([vllm-project/vllm#78483](https://github.com/vllm-project/vllm/issues/78483), cross-referencing open PR `#75368`).
  - **Already covered by open upstream PRs (not duplicated):** **F1** ([`#75551`](https://github.com/vllm-project/vllm/pull/75551)), **F5** ([`#74695`](https://github.com/vllm-project/vllm/pull/74695) & [`#75368`](https://github.com/vllm-project/vllm/pull/75368)), and **F6** ([`#72889`](https://github.com/vllm-project/vllm/pull/72889)) — independently confirming 5/5 `CONFIRMED_PR_WORTHY` defects. No maintainer has confirmed `#78482` or `#78483` yet.

## What was and was not run

- **No GPU was used.** The CUDA kernels are the literal upstream text, compiled for the CPU with g++. The math functions come from glibc instead of NVIDIA's library, and may differ in the last fp32 bit or two.
- `nvcc` merges multiply and add by default, so we built the kernels with and without merging. Every verdict was the same.
- `forward_native` is the real upstream Python, run on CPU PyTorch. On a GPU it uses other elementary functions, so we make no bit-exact parity claims.
- bf16 and fp16 activation inputs are exhaustive for |x| ≤ 65504: 36,608 and 63,488 values. fp32 inputs are a sample of 73,215 values.
- Not run: the Triton kernels, the fused activation-plus-quantization kernels, ROCm paths, and the external xIELU CUDA package.
- The brief names `csrc/quantization/fp8/`. At this commit the files are in `csrc/quantization/w8a8/fp8/`.

## Defects

Classes come from `AUDIT_PROTOCOL_FROZEN.md`: B1 spurious NaN or Inf, B2 wrong value or limit, B3 outside vLLM's own tolerance, B5 two paths disagree. "Random" counts how many of the 20 frozen seeds flag the defect; 10 or more counts as caught.

| ID | Class | Severity | Defect | Random | float64 |
|---|---|---|---|---|---|
| F1 | B1 | medium-low | `input_to_float8` returns NaN and scale 0 for small or zero fp16 tensors | 0/20 | catches |
| F2 | B1/B5 | low | `fused_add_rms_norm` returns NaN when an fp16 sum exceeds 65504 | 0/20 | catches |
| F3 | B3 | downgraded (not a vLLM bug) | `gelu_new` and `gelu_fast` exceed the bf16 tolerance vs exact tanh-GELU (intended HF-parity native-dtype rounding) | 0/20 against native, 20/20 against float64 | catches |
| F4 | B1 | very low | Dynamic per-tensor FP8 has no scale floor | 0/20 | catches |
| F5 | B5 | very low | Static FP8 guards a zero scale on one path only | 0/20 | catches |
| F6 | B2 | very low | Dynamic asymmetric INT8 turns a constant row into zeros | 0/20 | catches by round trip |
| F7 | B3 | low | One bf16 query permanently rounds an fp32 RoPE table | 0/20 with one dtype, 20/20 with mixed dtypes | catches |
| F8 | B1/B5 | very low | Native fp16 RoPE with YaRN overflows on a finite rotation | 0/20 | catches |

### F1: `input_to_float8` in fp16

- **Where:** `vllm/model_executor/layers/quantization/utils/fp8_utils.py:69-80`. The same lines are in `quant_utils.py:499-551` (`scaled_quantize`) when `compute_dtype` is `None`.
- **Cause:** in fp16 the floor `1e-12` rounds to 0, and `448 / amax` overflows once `amax` is below 0.00684. Zeros become `0 * inf = NaN`, other values saturate, and the returned scale is 0.
- **Measured:** 7,937 of 31,743 fp16 maxima fail on CPU PyTorch (7,936 with `amax <= 0.0068359375` overflow even under exact fp16 division; `0.006839752197265625` additionally overflows via CPU PyTorch's `448.0 * amax.reciprocal()`), as does an all-zero tensor. bf16 and fp32 are fine.
- **Reach:** GitHub code search and our partial checkout show `input_to_float8` called only from kernel tests. The one model that calls `scaled_quantize` (`mimo_v2.py`) passes fp32. This is a latent bug in a helper, not a serving bug.

### F2: `fused_add_rms_norm` in fp16

- **Where:** `csrc/layernorm_kernels.cu:138` and `:194` add in fp16. The native op adds in fp32 (`vllm/ir/ops/layernorm.py:54`).
- **Measured:** with 40000 + 40000 in one position, the CUDA kernel returns NaN there and 0 in the other 63. The native op returns all 64 values correctly.
- **Reach:** the residual itself is Inf on both backends, so later layers fail either way. The difference matters only for the last norm.

### F3: `gelu_new` and `gelu_fast` in bf16

- **Where:** `csrc/activation_kernels.cu:1372` and `:1379`; native code at `activation.py:568` and `:601`.
- **Cause:** each intermediate is rounded to bf16, so `1 + tanh(...)` loses most of its digits for negative inputs. At x = −3.0625 the result is 0 instead of −0.00297, which is 2.8 times the tolerance.
- **Measured:** 52 and 51 of 36,608 bf16 inputs are outside the tolerance. fp16 has none.
- **Control:** `gelu_tanh_kernel` in the same file computes the same function in fp32 and has none.
- **Why downgraded (not a vLLM bug):** vLLM applies this tolerance to CUDA against native (`test_activation.py:461-494`). Both `forward_native` and CUDA intentionally mirror Hugging Face `transformers`' native-dtype `NewGELU`/`FastGELU` formulas (`0` CUDA-vs-native violations); upgrading CUDA alone to fp32 would break `test_activation.py`, and fp32-computed `gelu_tanh_kernel` already exists (`activation_kernels.cu:204`). The error is real only against the mathematical `tanh-GELU` value.

### F4: dynamic per-tensor FP8 scale

- **Where:** `csrc/quantization/w8a8/fp8/common.cu:172` (`absmax_reduction_flat`) and `:199` (`segmented_max_reduction_strided`) set the scale with no floor. The guard at `common.cuh:46-47` covers only a scale of exactly 0.
- **Measured:** when the tensor maximum is below 1.32e-36, `1 / scale` is infinite. Zero inputs become NaN on the sm_100 path and 448 on earlier ones. This affects 992 of 18,303 bf16 maxima and no fp16 values.
- **Reach:** a whole tensor would have to be that small. The per-token kernel has a floor and is fine.

### F5: static FP8 with a zero scale

- **Where:** `common.cu:111` uses `1.0f / scale`, while `:104` uses the guarded reciprocal. The comment at `common.cuh:43-45` says zero data must quantize to zero.
- **Measured:** an all-zero row with scale 0 gives 0 at width 32 and 448 at width 24.
- **Reach:** it needs a stored scale of exactly 0 and a width or group size not divisible by 16 on CUDA (where dequantizing `448 * 0 = 0` hides it). The CPU backend (`csrc/cpu/fp8_quant.cpp:135-139`) has the same unguarded division and its `std::min(std::max(NaN, -448), 448)` propagates `NaN` (`0xff`/`0x7f`), which dequantizing (`NaN * 0`) does **not** hide.

### F6: dynamic asymmetric INT8

- **Where:** `csrc/quantization/w8a8/int8/scaled_quant.cu:243-252`.
- **Measured:** a row of 3.5 gets scale 0 and dequantizes to 0. An all-zero row is correct.
- **Reach:** every element of a token's hidden state would have to be equal and nonzero.

### F7: RoPE table downgrade

- **Where:** `vllm/model_executor/layers/rotary_embedding/base.py:106-131` (line 131 stores the low-precision copy) and `:256-257` (`forward_cuda` calls `_match_cos_sin_cache_dtype(query)` on device mismatch, contradicting `:253-254`).
- **Measured:** after one bf16 query, the same fp32 query has a maximum error of 8.8e-3, up from 3.9e-7. The fp32 tolerance is 1e-5.
- **Reach:** one module has to serve two dtypes through the native, CPU or XPU path, or through `forward_cuda` when the table starts on another device (which also destroys an intentionally FP32 table on its first BF16 query, explaining why `cohere_dspark.py:39-41` overrides `_match_cos_sin_cache_dtype`). The usual CUDA path does not store the copy once already on device.

### F8: native fp16 RoPE with YaRN

- **Where:** `vllm/ir/ops/rotary_embedding.py:16-32` multiplies in fp16. YaRN's table has values above 1 (`vllm/model_executor/layers/rotary_embedding/yarn_scaling_rope.py:76-85`, lines 82-83).
- **Measured:** at YaRN factor 4 with inputs of 60000, native returns Inf. The exact value is 57,319 and the CUDA kernel returns 57,312.
- **Reach:** it needs fp16 query or key values above about 57,500 and the native fallback.

## What passed

Every row was also run on both baselines where they apply. The random test flags 0 of 20 seeds, and `float64` gives the same verdict.

| Family | Checked | Result |
|---|---|---|
| A | `silu_and_mul`, `mul_and_silu`, GELU (erf, tanh), clamped SiLU (2 settings), `swigluoai`, `situ`, `fatrelu`, `quick_gelu`, `relu2` | No B1, B2, B3 or B5 |
| A | Packed CUDA versions of the gated kernels | Bit-identical to the scalar versions in bf16 and fp16 |
| B | FP8 conversion of every in-range bf16 and fp16 value | Matches exact nearest-even rounding |
| B | Per-token and per-group FP8 | No NaN; round trip within the format's error bound |
| B | Power-of-two (UE8M0) scales | All paths agree for every bf16 and fp16 maximum |
| B | All-zero blocks in the dynamic kernels | Quantize to 0 |
| C | RMSNorm, native and CUDA | Both use fp32 for the variance, so fp16 inputs above 256 do **not** overflow |
| C | GemmaRMSNorm `1 + weight` | Added in fp32; relative error at most 6e-8 |
| C | LayerNorm, native on CPU | Within tolerance; the Triton version was not run |
| D | Rotation, native against CUDA | Within tolerance; NeoX and GPT-J layouts agree exactly |

## Differences that are not bugs

- **Named approximations.** Over [−8, 8], tanh-GELU is within 4.74e-4 of true GELU, and QuickGELU within 2.04e-2. Both bounds are proved over the whole interval.
- **Constants.** `0.79788456f`, `0.7978845608` and `sqrt(2/pi)` give the same results to within 1.7e-6 (proved bound). The largest difference we could show is 2.6e-10.
- **Large gates.** With a second input of 16376, GELU errors for x between about −1.8 and −6.4 are amplified past the tolerance (up to 514 inputs per path). This slice is outside the frozen set {1, −1, 0.5} for GELU, so we report it but do not count it. PyTorch's own GELU does the same.
- **xIELU in bf16 and fp16.** 73 and 248 inputs exceed the default tolerance because terms cancel. The `float64` random test catches this 20/20. We found no upstream kernel test for xIELU, so there is no vLLM tolerance to break.
- **RoPE tables at long context.** fp32 tables are off by up to 4.8e-3 at position 131071 with base 1e6, and 6.3e-3 with NTK scaling. The cause is fp32 rounding of the frequency. The code comments say it aims to match Hugging Face, so we treat this as intended.
- **Scale floors.** The native per-group path has a higher scale floor than CUDA, so tiny groups get different scales. The dequantized values still agree within tolerance.
- **ROCm maximum of 224.** vLLM uses 224 instead of 240 on purpose and says so in `csrc/quantization/utils.cuh:31`.

## What Arb added

- **No extra defects.** `float64` gave the same classification on every activation input. The two references sometimes differ in the last bit, but never enough to change a verdict.
- **Proofs over whole intervals.** Arb bounds the fp32 rounding error of three CUDA formulas for every real input in range: SiLU and QuickGELU at 2.4e-6 on [−20, 20], and tanh-GELU at 1.1e-6 on [−5, 5]. All are inside vLLM's 1e-5 tolerance. Sampling in `float64` cannot prove this. The proofs assume correctly rounded `exp` and `tanh` and no merged multiply-add.

This audit is not evidence that Arb finds more vLLM bugs than a careful `float64` test. What found the bugs was exhaustive and adversarial inputs.

## Reproduce

```bash
.venv/bin/python experiments/eml_certify_vllm/run_audit.py          # rewrites the JSON
.venv/bin/python -m pytest tests/test_eml_certify_vllm.py           # needs pytest, which .venv lacked
.venv/bin/python experiments/eml_certify_vllm/repros/f1_input_to_float8_fp16_nan.py
```

Repros F2 to F6 run in about 0.1 s once their small kernel is compiled; the first run compiles it and took up to 6 s on a busy machine. F1, F7 and F8 took 2.6 s, nearly all of it `import torch`, so they miss the 2 s target on this machine.

The audited upstream files are copied into `experiments/eml_certify_vllm/vendor/` and checked against the commit's git hashes, so `/tmp/vllm_audit` is not needed. `g++` is required.
