# eml-certify Round 1 audit of upstream `pytorch/ao` (`torchao`) kernels

**Upstream:** `pytorch/ao` (`torchao`) at `3e2683f61744f8de603b58414ce5ef837eb593d9` (`/tmp/torchao_audit`, 28 December 2026).
**Data:** [`EML_CERTIFY_TORCHAO_AUDIT.json`](EML_CERTIFY_TORCHAO_AUDIT.json). **Code:** `experiments/eml_certify_torchao/`. **Tests:** [`test_eml_certify_torchao.py`](../../tests/test_eml_certify_torchao.py).

> **Corrected by the Round 2 cross-family audit (28 December 2026).** See [`AUDIT_R2_TORCHAO_CLAUDE.md`](AUDIT_R2_TORCHAO_CLAUDE.md) for each verdict and what changed. Main changes: F4 is already tracked upstream, only F7 (narrowed) and F11 are worth a PR, and seven severities changed.

## Result

- Core symmetric affine quantization (`MappingType.SYMMETRIC`), `float8_utils.amax_to_scale` / `to_fp8_saturated` / `hp_tensor_to_float8_dynamic`, `to_mx(..., ScaleCalculationMode.RCEIL)` and `FLOOR`, sub-byte `fp4_e2m1`/`fp6_e2m3`/`fp6_e3m2` nearest-even conversion, E8M0 scale/reciprocal decoding, `pack_uint4`/`unpack_uint4`, single-level `NVFP4Tensor`, and ordinary `randn` `to_nf4` all pass our exhaustive and adversarial checks (**16/16** passed checks).
- We found **11 confirmed reproducible numerical defects** (**F1–F11**, **11/11** reproduced with standalone repro scripts printing `REPRODUCED`), spanning all four families:
  - **1 high:** **F2** (asymmetric `IntxFakeQuantizer` with `PerGroup`/`PerAxis` corrupts ordinary `randn` tensors by 87×–355×).
  - **1 medium-high:** **F1** (zero-row and small-`fp16` `NaN` in the `Float8Tensor` scale path).
  - **4 medium:** **F3** (`SYMMETRIC_NO_CLIPPING_ERR` on unsigned dtypes), **F4** (two-level `NVFP4` all-zero `NaN`), **F7** (`1.0 / scale` overflow with `fp16` scales), **F11** (`AffineQuantizedMSEObserver` symmetric search under `ASYMMETRIC`).
  - **5 low:** **F5**, **F6**, **F8**, **F9**, **F10** (extreme inputs, or code with no default caller).
- **No finding needs 256-bit `flint.arb` (`arb_unique_findings = 0`).** All 11 repros detect their defect with plain torch assertions and no high-precision reference. A `float64`/Arb reference was evaluated for only 3 findings (F3, F6, F7), and the two agreed each time. Round 1 reported 11/11 "catches" for both oracles from hard-coded flags. Adversarial boundary probing and cross-path checks found the bugs, not extra mantissa bits.
- A **20-seed `randn` baseline** catches only **2 of 11** defects (`F2` `20/20`, `F3` `20/20`; `F10` flags `5/20`, below the `>= 10/20` threshold; the other 8 flag `0/20`). Zero-mean `randn` is blind to F11: on ReLU, GELU and sigmoid outputs it fails on `20/20` seeds.
- **Upstream status (issues, PRs and PR comments in `pytorch/ao`, re-checked in Round 2 against `main` @ `3e2683f6` on 28 December 2026):**
  - **Filed new non-duplicate issues (2):** **F11** ([pytorch/ao#5280](https://github.com/pytorch/ao/issues/5280)) and **F7** ([pytorch/ao#5281](https://github.com/pytorch/ao/issues/5281), public `scale_dtype=torch.float16` configs, cross-referencing `#5241`/`#5242`). No maintainer has confirmed `#5280` or `#5281` yet.
  - **Low-severity unreported (5, not filed):** **F5**, **F6**, **F8**, **F9**, **F10**.
  - **Tracked (4):** **F1** (`#4713`, `#5229`, PRs `#4714`, `#5234`), **F2** (`#5193`, PR `#5194`), **F3** (open PR `#5231`, closed PR `#5078`), **F4** (open PR `#5002`, both halves).

## What was and was not run

- **Zero shims, literal upstream code:** Every test executes `/tmp/torchao_audit/torchao` directly via `PYTHONPATH=/tmp/torchao_audit .venv/bin/python` on PyTorch `2.16.0+cu132`, Python `3.13.15`, `python-flint` `0.9.0` (`arb` `dps = 80`, >256 bits).
- **CPU PyTorch only (no GPU):** CUDA, Triton, and MSLK kernels (`mxfp8_quantize_cuda`, `triton_to_mxfp8_dim0/dim1`, `mslk_quantize_nvfp4`, `torch._scaled_mm`, `torch.ops.triton.quantize_fp8_*`) were not executed.
- **Layout note at SHA `3e2683f6`:** `torchao/dtypes/` and `choose_qparams_affine_floatx` do not exist at this SHA; `NF4Tensor` / `to_nf4` live at `torchao/quantization/quantize_/workflows/nf4/nf4_tensor.py` (exported from `torchao.quantization`), and sub-byte floatx conversions live at `torchao/prototype/custom_fp_utils.py` (wrapped in `torchao/prototype/mx_formats/kernels.py`).
- **Exhaustive coverage:** All `31,743` positive finite `fp16` maxima (`0x0001..0x7BFF`) and `32,639` positive finite `bf16` maxima (`0x0001..0x7F7F`) were swept exhaustively for `amax_to_scale`, `_choose_scale_float8`, `dynamically_quantize_per_channel`, `per_tensor_amax_to_scale`, `to_mx(RCEIL)`, and `_f32_to_floatx_unpacked`.

## Defects

Classes: `B1` spurious NaN/Inf on finite valid inputs, `B2` wrong value / silent erasure / broken round-trip or zero-point mismatch, `B3` outside tolerance / rounding bug, `B5` cross-path or cross-dtype disagreement. "Random" reports how many of 20 frozen `randn` seeds flag the defect (`>= 10/20` counts as detected).

| ID | Family | Class | Severity | Defect | Random | float64 | Arb | Upstream status |
|---|---|---|---|---|---|---|---|---|
| F1 | B | B1/B5 | medium-high | `_choose_scale_float8` / `Float8Tensor.from_hp` / `Float8FakeQuantizer` emit `scale=0` and `NaN` on zero rows & small normal `fp16`/`bf16` rows | 0/20 | not evaluated | not evaluated | Tracked (`#4713`, `#5229`, PRs `#4714`, `#5234`) |
| F2 | D | B2/B5 | high | `IntxFakeQuantizer` asymmetric `PerGroup`/`PerAxis` truncates tinygemm FLOAT `zero_point` to `int32` and feeds it to INT-domain fake quant | 20/20 | not evaluated | not evaluated | Tracked (`#5193`, PR `#5194`) |
| F3 | A | B2 | medium | `SYMMETRIC_NO_CLIPPING_ERR` divides by `quant_min=0` and `quant_max` instead of `(q - zp)` on `uint8`/`uint4` | 20/20 | catches | catches (tie) | Tracked (open PR `#5231`, closed PR `#5078`) |
| F4 | C | B1/B2 | medium | Two-level `NVFP4` emits all-`NaN` on all-zero tensors and corrupts zeros to `-1.5 * scale` on normal tensors with `amax < 7.9e-36` | 0/20 | not evaluated | not evaluated | Tracked (open PR `#5002`, both halves) |
| F5 | C | B1 | low | `to_mx(ScaleCalculationMode.EVEN)` overflows int32 bit-addition to `+inf` -> E8M0 `255` (`NaN`) on finite `bf16`/`fp32` blocks | 0/20 | not evaluated | not evaluated | **Unreported** |
| F6 | A | B1 | low | `ASYMMETRIC` `choose_qparams_affine` overflows `(max - min)` to `+inf` -> all-`NaN` dequant on finite `fp16`/`bf16`/`fp32` | 0/20 | catches | catches (tie) | **Unreported** |
| F7 | A | B1/B2/B5 | medium | `quantize_affine` computes `input * (1.0 / scale)` in `fp16`; scales `< 1.527e-5` overflow reciprocal to `+inf` (1-bit collapse + `NaN` vs `0` B5 split) | 0/20 | catches | catches (tie) | **Partially tracked** (helper in PR `#5241`; public `scale_dtype=fp16` configs unreported) |
| F8 | A | B2 | low | `_choose_qparams_affine_dont_preserve_zero` clamps the INT `zero_point`, so any row whose range excludes zero is wrong (constants erased to `~0`) | 0/20 | not evaluated | not evaluated | **Unreported** |
| F9 | D | B1/B2 | low | `to_nf4` overflows `2 * scaler_absmax` -> `NaN` on huge inputs; all-zero blocks encode as `nf4[0] = -1.0`, with error inside ordinary double-quantization error | 0/20 | not evaluated | not evaluated | **Unreported** |
| F10 | A | B1 | low | `_choose_qparams_and_quantize_scale_only_sinq` produces `NaN` on zero/constant rows; no in-repo caller outside its unit test | 5/20 | not evaluated | not evaluated | **Unreported** |
| F11 | D | B2/B3 | medium | `AffineQuantizedMSEObserver.line_search` forces symmetric `[-thres, +thres]` under `MappingType.ASYMMETRIC`; on one-sided activations it loses to plain MinMax | 0/20 | not evaluated | not evaluated | **Unreported** |

### F1: `_choose_scale_float8` / `Float8Tensor.from_hp` / `Float8FakeQuantizer` zero & small-`fp16` `NaN`

- **Where:** `torchao/quantization/quant_primitives.py:2234-2249` (`_choose_scale_float8`) & `:2321` (`_quantize_affine_float8`), `torchao/quantization/quantize_/workflows/float8/float8_tensor.py:235-242`, `torchao/quantization/qat/fake_quantizer.py:90-98, 139-146`.
- **Cause:** `_choose_scale_float8` leaves `hp_value_lb=None` by default and computes `scale = max_abs / quant_max` in the **input dtype** before `.to(torch.float32)`. `_quantize_affine_float8` then divides `tensor_fp32 / scale_expanded`, yielding `0.0 / 0.0 = NaN`. Even when `Int4WeightFakeQuantizer._fp8_activations_forward` explicitly passes `hp_value_lb=1e-12`, `torch.clamp(max_abs, min=1e-12)` in `float16` rounds `1e-12` to `0.0`.
- **Measured:**
  - All-zero `(4, 16)` tensors produce `64/64` `NaN` in `Float8Tensor.from_hp(...).dequantize()` across all 6 `(fp32/bf16/fp16) × (e4m3fn/e5m2)` combinations, and in `Float8FakeQuantizer` (`64/64` `NaN`) and `Int4WeightFakeQuantizer` (`128/128` `NaN` in `fp16`).
  - Exhaustive `fp16` positive `amax` sweep (`31,743` patterns): **`224` rows** fail with `scale=0` and `NaN` for `e4m3fn` (`amax <= 1.335e-5`), and **`5,888` rows** fail for `e5m2` (`amax <= 1.709e-3`, inside the normal `fp16` range; `e5m2` is not the default dtype).
  - Exhaustive `bf16` positive `amax` sweep (`32,639` patterns): **`224` rows** fail for `e4m3fn` (`amax <= 2.057e-38`) and **`1,120` rows** fail for `e5m2` (`amax <= 2.633e-36`).
  - Cross-path (`B5`): `torchao.float8.float8_utils.hp_tensor_to_float8_dynamic` upcasts `amax` to `float64` and clamps `min=1e-12`, returning finite zeros on the identical `fp16` all-zero input.

- **Upstream fix coverage (Round 2):** the `#5234` formula (upcast before clamp and divide) clears every failing `fp16` row, and its review thread names the `hp_value_lb=1e-12` case too. The `#4714` clamp runs in the input dtype and fixes no `fp16` row (224 and 5,888 still fail).

### F2: `IntxFakeQuantizer` asymmetric `PerGroup` / `PerAxis` zero-point domain mismatch

- **Where:** `torchao/quantization/qat/fake_quantizer.py:313-332` and `torchao/quantization/utils.py:229-268`.
- **Cause:** For `is_symmetric=False`, `_per_channel_or_group_forward` calls `get_groupwise_affine_qparams(x, bit_width, group_size, scale_precision, eps=self.config.eps)` without forwarding `zero_point_domain` or `preserve_zero`. `get_groupwise_affine_qparams` defaults to `zero_point_domain=ZeroPointDomain.FLOAT, preserve_zero=False`, computing a floating-point tinygemm zero point for unsigned `[0, 2^b - 1]`. Line 320 casts that float to `int32`, and line 324 feeds it to `_fake_quantize_per_channel_group(..., zero_point_domain=ZeroPointDomain.INT)` with signed `quant_min/quant_max`.
- **Measured:**
  - Flagged by **20/20** ordinary `randn` seeds.
  - On `torch.randn(4, 32)` (`int8`): `PerTensor` max error is `0.0093`, whereas `PerGroup(8)` max error explodes to `0.8102` (**87× worse**).
  - On `torch.randn(4, 32) + 3.0`: `int8` `PerTensor` max error is `0.0102`, while `PerGroup(8)` is **`3.6267` (355× worse)** and `PerAxis(0)` is **`3.3331` (327× worse)**; `int4` `PerGroup(8)` max error is `4.3454` vs `0.1537` reference; `uint4`/`uint8` `PerGroup(8)` max errors are `3.2089` / `3.0003`.
  - A constant `[5.0, ...]` row is erased to `0.000122`, and `scale_precision=torch.float16` on all-zero `fp16` produces `64/64` `NaN`.

### F3: `SYMMETRIC_NO_CLIPPING_ERR` broken on unsigned dtypes (`uint8`, `uint4`)

- **Where:** `torchao/quantization/quant_primitives.py:1505-1509` (`choose_qparams_affine_with_min_max`) and `:1594-1598` (`_choose_qparams_affine`).
- **Cause:** `smin = min_val_neg / float(quant_min)` and `smax = max_val_pos / float(quant_max)` omit subtracting `zero_point = int((quant_max + quant_min + 1) / 2)`. For `uint8` (`[0, 255]`, `zp=128`) and `uint4` (`[0, 15]`, `zp=8`), `quant_min == 0` gives `smin = -inf` (or `NaN` for `0/0`), so `smin > smax` is always `False`, while `smax = max_val_pos / 255` is half the required `max_val_pos / 127`.
- **Measured:**
  - Flagged by **20/20** ordinary `randn` seeds (`uint8`).
  - On `[0, 1, 2, 3]` (`fp32`, `uint8`): `scale = 0.01176` (reference `0.02362`), clipping `3.0` to **`1.494`** (`max_err = 1.506`, 50% clipping — directly violating `SYMMETRIC_NO_CLIPPING_ERR`'s docstring).
  - On `[-4, -3, -2, -1]`: `smax = 0`, `scale` clamps to `eps = 1.175e-38`, silently erasing all values to `-1.50e-36` (`max_err = 4.0`). Identical across `fp32`, `bf16`, `fp16` and `uint4`.

- **Reach (Round 2):** `IntxWeightOnlyConfig` rejects unsigned dtypes. The public route is QAT: `IntxFakeQuantizeConfig(torch.uint8, PerTensor(), mapping_type=SYMMETRIC_NO_CLIPPING_ERR)` gives max error `1.71` on `randn`, against `0.013` for `int8`. Open PR `#5231` turns this input into a `ValueError`.

### F4: Two-level `NVFP4` all-zero `NaN` and normal-range `< 7.9e-36` zero-slot corruption

- **Where:** `torchao/prototype/mx_formats/nvfp4_tensor.py:769` (`per_tensor_amax_to_scale`), `:837, 844-845` (`nvfp4_quantize`), and `torchao/prototype/custom_fp_utils.py:93-130` (`_f32_to_floatx_unpacked`).
- **Cause:**
  1. `per_tensor_amax_to_scale(amax) = amax.float() / 2688.0` has no lower bound. On all-zero tensors, `per_tensor_scale = 0.0`, so `scaled_block_scales = block_scale_fp32 / 0.0 = NaN`, storing `NaN` in `float8_e4m3fn` scales and returning all-`NaN` on dequantization.
  2. On nonzero normal tensors with `amax < 2688.0 / fp32_max ≈ 7.899e-36` (well above `fp32`/`bf16` `min_normal = 1.175e-38`!), line 844 computes `reciprocal_scale = (1.0 / per_tensor_scale) / scaled_block_scales_fp32`. Here `1.0 / per_tensor_scale` overflows `fp32` to `+inf`, so every `0.0` element computes `0.0 * inf = -NaN`. Then `_f32_to_floatx_unpacked` routes `NaN` through the `normal_mask` branch (since `NaN >= max_normal` and `NaN < min_normal` are both `False`), encoding `-NaN` as `-1.5`!
- **Measured:**
  - All-zero `(2, 32)` tensor (`fp32` and `bf16`): `4/4` block scales are `NaN`, `64/64` dequantized elements are `NaN`.
  - Exhaustive `bf16` sweep: **`1,320` of `32,639`** positive `bf16` maxima (`1,193` normal `bf16` values, up to `7.899e-36`) overflow `1.0 / per_tensor_scale` to `+inf`.
  - On `[1e-36, 0.0, ...]` (`fp32`): all `16/16` zero entries corrupt to **`-2.50e-37`** (`-1.5 * scale`) instead of `0.0`.
- **Upstream (Round 2):** open PR `#5002` ("Fix NaN from all-zero input in two-level scaling") reports that zero-padded video activations trigger this and render black frames. A comment on it dated `2026-12-28T03:29:09Z` reports half (2) with the same `amax = 1e-36` and the same `-2.5e-37` values. The PR diff fixes half (1) only; the `min=EPS` clamp requested in review fixes both. Half (2) has an absolute error of about `1e-37`.
- **Reach:** Default path in `NVFP4DynamicActivationNVFP4WeightConfig`, `NVFP4WeightOnlyConfig`, `NVFP4FakeQuantizedLinear`, and `nvfp4_training`.

### F5: `to_mx(ScaleCalculationMode.EVEN)` int32 bit-addition overflow to E8M0 `255` (`NaN`)

- **Where:** `torchao/prototype/mx_formats/mx_tensor.py:310-355`.
- **Cause:** `ScaleCalculationMode.EVEN` rounds `max_abs` in-place via `(max_abs_i32 + (1 << (23 - mbits - 1))) & mask` BEFORE extracting the exponent and subtracting `target_max_pow2`. When `max_abs` is in exponent `254` with high mantissa bits set (`>= 2^127 * (2 - 2^{-(mbits+1)})`), the integer addition carries into exponent `255` (`+inf`), causing `torch.isfinite(max_abs)` at line 352 to evaluate `False` and overwrite `scale_e8m0_biased` with `255` (`NaN`), even though the true scale exponent (`2^113`..`2^126`) is representable in E8M0 (`0..254`). A correct scale would not rescue the block maximum: it rounds to `2^128` and decodes to `+inf`, as `RCEIL` already does on this input. The avoidable harm is `NaN` in the other 31 elements, for block maxima within about 12.5% of `fp32` max (`fp4`) or closer. `EVEN` is an opt-in mode.
- **Measured:** On finite `3.38e38` (both `fp32` and `bf16`, strictly below `bf16_max = 3.3895e38`), **all 5 MX element dtypes** (`e4m3fn`, `e5m2`, `fp6_e2m3`, `fp6_e3m2`, `fp4_e2m1`) emit `e8m0 = 255` and `32/32` `NaN` on dequantization (including all 31 zero entries in the block). For `fp4_e2m1`, the threshold drops to `2.977e38` (verified at `3.057e38` in `bf16`). Control: `ScaleCalculationMode.FLOOR` succeeds cleanly (`0` `NaN`, finite dequant) on every case.

### F6: `ASYMMETRIC` `(max_val_pos - min_val_neg)` overflow to `+inf` -> all-`NaN`

- **Where:** `torchao/quantization/quant_primitives.py:1360` (`_choose_qparams_affine_tinygemm`), `:1431` (`_choose_qparams_affine_dont_preserve_zero`), `:1513` (`choose_qparams_affine_with_min_max`), `:1602` (`_choose_qparams_affine`); also `fake_quantizer.py:183`, which upcasts to `fp32` first and so cannot overflow on `fp16` input.
- **Cause:** Computes `(max_val_pos - min_val_neg) / float(quant_max - quant_min)` in `input.dtype`. Whenever `max_val_pos - min_val_neg > finfo(input.dtype).max` (e.g., `[-40000, 40000]` in `fp16` where the true `int8` scale is `313.73`, or `[-2e38, 2e38]` in `bf16`/`fp32` where the true scale is `1.56e36`), the subtraction overflows to `+inf`, producing `scale = +inf`, `quant = zero_point`, and `dequant = 0 * inf = NaN`.
- **Measured:** All 4 elements become `NaN` in `dequantize_affine`, `_fake_quantize_affine`, and `_dequantize_affine_tinygemm` across `fp16`, `bf16`, and `fp32`.

- **Reach (Round 2):** a public `fp16` path exists. A half-precision linear layer under `Int8DynamicActivationIntxWeightConfig` returns `NaN` for a token whose activations span `[-40000, 40000]`. The span must exceed `65504`, so one-sided `60000` is fine.

### F7: `quantize_affine` `fp16` reciprocal overflow (`input * (1.0 / scale)`)

- **Where:** `torchao/quantization/quant_primitives.py:514, 746, 1559`; `torchao/quantization/utils.py:179, 251`; `torchao/quantization/quant_api.py:1390-1411`.
- **Unreported public path (Round 2):** `IntxWeightOnlyConfig(scale_dtype=torch.float16)` and `Int8DynamicActivationIntxWeightConfig(weight_scale_dtype=torch.float16)` cast the scale to `fp16` with no floor, then requantize. In an `int8` per-channel layer, a row with `amax = 4.1e-4` keeps only its signs (codes `-128`/`127`): relative error `1.68`, against `0.006` with the default scale dtype. Rows of ordinary size are unaffected. For `int8`, the row must have `amax` below about `1.9e-3`.
- **Tracked part:** open PR `#5241` takes `dynamically_quantize_per_channel` from `6,139` failing rows to `0`, not just the zero row.
- **Cause:** `_quantize_affine_no_dtype_cast` computes `input * (1.0 / scale)` in `input.dtype` instead of `input / scale` (or `fp32`). In `float16`, ANY valid positive scale `< 1 / 65504 ≈ 1.5266e-5` overflows `1.0 / scale` to `+inf`. Three upstream callers produce such `fp16` scales: `dynamically_quantize_per_channel` (passes `fp32` `smallest_normal = 1.175e-38` as `eps`), `get_groupwise_affine_qparams(..., dtype=torch.float16)` (defaults to `eps=1e-6`), and `choose_qparams_affine(fp32_x, ..., scale_dtype=torch.float16)` (clamps with `fp32` `smallest_normal` before casting to `fp16`, yielding `scale = 0.0`).
- **Measured:**
  - Exhaustive `fp16` sweep on `dynamically_quantize_per_channel(int8)`: **`6,139` of `31,743`** positive `fp16` maxima (`amax <= 0.001948`) produce `1.0 / scale == inf` (or `scale == 0`).
  - Concrete row `[0.001, 0.0005, 0.0001, 0.0, ...]`: `scale = 7.868e-6`, `1.0 / scale = inf`. Element `0.0001` should quantize to `13` (`float64` & `arb`), instead saturates to `127` (1-bit sign collapse, 10× error). Zero elements become `NaN` in `_quantize_affine_no_dtype_cast` and `_fake_quantize_affine`, but silently turn into `0` via undefined `NaN -> int8` cast in `quantize_affine` (`B5` cross-path disagreement).
  - Control: `get_groupwise_affine_qparams(..., dtype=fp16)` on zero tensors returns `NaN` in `ZeroPointDomain.INT` (`input * (1.0 / scale)`) but finite zeros in `ZeroPointDomain.FLOAT` (`(input - min_val) / scale`), isolating the reciprocal formula as the exact cause.

### F8: `_choose_qparams_affine_dont_preserve_zero` fails when the range excludes zero

- **Where:** `torchao/quantization/quant_primitives.py:1431-1435`.
- **Cause:** `zero_point = quant_min - round(min_val / scale)` is clamped to `[quant_min, quant_max]`. When the row's range excludes zero, the correct integer zero point lies outside that interval, so the clamp discards the offset. Constant nonzero rows are the extreme case, not the only one.
- **Measured:** inputs in `[5, 6]` have max error `5.02`, against `0.012` for the ordinary `preserve_zero=True` function; inputs in `[1, 2]` have `1.02` against `0.004`. Constant `5.0` dequantizes to `2.998e-36` (`fp32`/`bf16`) and `0.01556` (`fp16`).
- **Reach:** private helper, used only when a caller explicitly selects `ZeroPointDomain.INT` with `preserve_zero=False` (`get_groupwise_affine_qparams`, PARQ `UnifTorchaoQuantizer`, `_AffineFakeQuantizedTensor`). No default does.

### F9: `to_nf4` double-quantization scaler overflow (and zero-block encoding)

- **Where:** `torchao/quantization/quantize_/workflows/nf4/nf4_tensor.py:762, 800, 822, 878-879`.
- **Cause:**
  1. `convert_to_norm_float_weight` computes `scaled_blocks = blocks / scales` without guarding `scales == 0`. All-zero blocks yield `0.0 / 0.0 = NaN`, and `quantize_tensor_nearest(NaN, nf4)` returns index `0` (`nf4[0] = -1.0`, packed byte `0x00`) instead of index `7` (`nf4[7] = 0.0`, packed byte `0x77`). Whenever double quantization introduces a nonzero rounding error `ε` into that block's scaler (e.g., when another block in the same `scaler_block_size` is larger), every `0.0` in the block dequantizes to `-1.0 * ε`.
  2. `double_quantize_scalers` computes `quantization_factor = 256 / (2 * scaler_absmax)` in `input.dtype`. Whenever `scaler_absmax > dtype_max / 2` (`> 32768` in `fp16`, `> 1.70e38` in `fp32`/`bf16`), `2 * scaler_absmax` overflows to `+inf`, setting `quantization_factor = 0.0`, and `dequantize_scalers` divides `int8 / 0.0` -> `NaN`.
- **Measured:**
  - All-zero block 0 alongside a `100.0` block in `fp32`: packed byte is `0x00` (`nf4[0] = -1.0`), and all 64 zeros dequantize to `+0.2481`. **This is not extra corruption:** the neighbouring `0.1` blocks in the same group have error `0.3481`, because one `100.0` block sets the shared `int8` scaler step. On a `256×256` weight at `0.02` scale with one zero row, that row decodes to exactly `0.0`.
  - Large block (`65000` in `fp16`, `2.0e38` in `bf16`/`fp32`) in a `(64, 64)` tensor: `quantization_factor[0] = 0.0`, poisoning **`1,024 / 4,096`** elements (the entire 16-block scaler group) with `NaN`.

### F10: `_choose_qparams_and_quantize_scale_only_sinq` `NaN` on zero/constant rows

- **Where:** `torchao/quantization/quant_primitives.py:2170, 2179, 2185, 2191`.
- **Cause:** Two compounding bugs in the Sinkhorn loop: (1) default `compute_dtype=torch.float16` clamps `std / q_min` and `scale_s` with `min=1e-8`, which rounds to `0.0` in `float16` (`smallest_subnormal_fp16 = 5.96e-8`), causing `W_hat / 0.0 = NaN` immediately on any zero or constant row/column; (2) even in `compute_dtype=torch.float32`, dividing a nonzero constant row (`std = 0`) by `q = clamp(0, min=1e-8) = 1e-8` multiplies `W_hat` by `1e16` per iteration, overflowing to `+inf -> NaN` by iteration 3. Additionally, 20 Sinkhorn iterations in `fp16` overflow `scale_row_sinkhorn` on `5/20` `torch.randn((4, 64), dtype=torch.float16)` seeds. That rate comes from the 4-row shape: it is `0/20` at 8, 32 and 128 rows.
- **Reach (Round 2):** private function with no in-repo caller except its unit test. If used at the `fp16` default, one zero row in a `128×256` weight turns all `512/512` row scales into `NaN`.
- **Measured:** `100%` `NaN` on `all_zero_fp16`, `constant_fp16`, `single_const_row_fp16`, and `constant_fp32`; `5/20` `fp16` `randn` seeds produce `NaN`.

### F11: `AffineQuantizedMSEObserver` forces symmetric `[-thres, +thres]` under `MappingType.ASYMMETRIC`

- **Where:** `torchao/quantization/observer.py:358-367`.
- **Cause:** `line_search` computes `range_val = max(|min_val|, max_val)` and evaluates `loss_fn(input, -thres, thres)` for every step, overwriting `min_val` with `-thres` and `max_val` with `+thres` regardless of `self.mapping_type`. On one-sided distributions (such as ReLU activations), this throws away half the asymmetric quantization grid. The class is public in `torchao.quantization.observer` but no built-in config uses it.
- **Ordinary data (Round 2, `int4`, `(8, 512)`, 20 seeds each):** the MSE-minimizing observer has worse MSE than plain MinMax on `20/20` seeds for ReLU (`2.87×`), GELU (`2.59×`) and sigmoid (`3.47×`). On zero-mean `randn` it is better (`0.79×`), which is why the baseline missed it. The upstream unit test covers `SYMMETRIC` only. Open observer PRs `#5106`, `#5110` and `#5111` do not touch the search range.
- **Measured:** On uniform positive inputs in `[1.0, 2.0]` (`int4`, `PerRow`, `ASYMMETRIC`), `AffineQuantizedMinMaxObserver` keeps `[1.022, 1.997]` (`MSE = 0.001495`), while `AffineQuantizedMSEObserver` outputs `[-1.877, +1.877]` (`MSE = 0.005449`, **`3.64×` worse MSE**).

## What passed

| Family | Checked | Result |
|---|---|---|
| A | `choose_qparams_affine` + `quantize_affine` / `dequantize_affine` (`SYMMETRIC`, `int8`/`uint8`/`int4`/`uint4`, `fp32`/`bf16`/`fp16`) on zeros, constants, subnormals | Pass |
| A | `SYMMETRIC_NO_CLIPPING_ERR` on signed `int8`/`int4` (`fp32`/`bf16`/`fp16`) on zeros, constants, `randn` | Pass |
| A | `ASYMMETRIC` (`preserve_zero=True`) on normal-range zeros and constant rows (`fp32`/`bf16`/`fp16`) | Pass |
| B | `float8_utils.amax_to_scale` exhaustive `fp16` (`31,744`) + `bf16` (`32,640`) × `{e4m3fn, e5m2}` (`128,768` cases) vs `float64` & 256-bit `arb` (`<= 0.5 ULP`) | Pass (`0` mismatches) |
| B | `float8_utils.to_fp8_saturated` finite saturation on extremes, zeros, subnormals | Pass |
| B | `float8_scaling_utils.hp_tensor_to_float8_dynamic` on all-zero & subnormal `fp32`/`bf16`/`fp16` | Pass |
| C | `to_mx(ScaleCalculationMode.RCEIL)` exhaustive `bf16` (`32,639`) × 5 element dtypes (`163,195` cases) vs `float64` & 256-bit `arb` | Pass (`0` mismatches) |
| C | `_f32_to_floatx_unpacked` / `_floatx_unpacked_to_f32` (`fp4_e2m1`, `fp6_e2m3`, `fp6_e3m2`) exhaustive `fp16` + exact midpoints `±1 fp32 ULP` (`95,439` cases) | Pass (`0` mismatches) |
| C | `to_mx(ScaleCalculationMode.FLOOR)` + `to_dtype` on zeros, `-0.0`, constants, subnormals, `3.38e38` across all 5 element dtypes | Pass |
| C | Single-level `NVFP4Tensor.to_nvfp4` (`per_tensor_scale=None`) on zeros, constants, subnormals, `3.38e38` | Pass |
| C | `get_fp_scale` & `_e8m0_scale_to_reciprocal_fp32` exhaustive `256/256` E8M0 byte encodings | Pass (`0` mismatches) |
| C | `pack_uint4` / `unpack_uint4` exhaustive `256/256` nibble pairs | Pass (`0` mismatches) |
| D | `IntxFakeQuantizer` symmetric (`PerTensor`, `PerGroup`, `PerAxis`) on `fp32`/`bf16` `randn` | Pass |
| D | `AffineQuantizedMinMaxObserver` single-dtype multi-batch calibration (`SYMMETRIC`, `fp32`/`bf16`/`fp16`) | Pass |
| D | `to_nf4` on ordinary normal-range `randn` weights (`fp32`/`bf16`/`fp16`) | Pass |
| D | `Int4WeightFakeQuantizer(activation_dtype=bf16)` on normal-range zeros and `randn` | Pass |

**Strength of these passes (Round 2):** the `SYMMETRIC`, `AffineQuantizedMinMaxObserver` and `to_nf4` rows assert finiteness, not accuracy. Measured over 20 `randn` seeds, `SYMMETRIC` `int8` error is at most `0.50` steps in `fp32`, `0.57` in `fp16` and `1.11` in `bf16`; the last is `bf16` arithmetic rounding.

## Auxiliary notes & non-bugs excluded

- **Unpromoted lead (Round 2):** `IntxFakeQuantizeConfig(torch.uint8, PerGroup(8))` with plain `SYMMETRIC` mapping uses `zero_point = 0` on `[0, 255]`, so every negative value becomes `0` (max error `2.61` on `randn`; `PerTensor` gives `0.013`). It is separate from F3 and needs its own duplicate and intent check.

- **Tracked auxiliary defect (not double-counted):** `_fake_quantize_affine_cachemask` (`quant_primitives.py:1188`) computes `mask = (q >= quant_min) & (q <= quant_max)` *after* `q` was already clamped inside `_do_fake_quantize_affine`, returning an all-`True` mask even for `±1000.0` outliers (already tracked in open issue `pytorch/ao#5176`). Also observed: `AffineQuantizedMinMaxObserver` preserves its initial `bf16` buffer dtype when later fed `fp32` batches (truncating `1.003` to `1.0`), and `choose_qparams_affine_with_min_max(..., zero_point_dtype=None)` returns float `zero_point` for `SYMMETRIC` vs `int32` for `ASYMMETRIC`.
- **Excluded as non-bugs (inherent format rounding or documented semantics):**
  - `to_mx(RCEIL/CEIL)` dequantizing `3.4e38` to `+inf`: `3.4e38 / 2^120 = 255.78` rounds to `256.0` in `e4m3fn`, and `256 * 2^120 = 2^128 > fp32_max`. Unavoidable round-to-nearest overflow at the top quantization step.
  - `hp_tensor_to_float8_dynamic(..., round_scales_to_power_of_2=True)` dequantizing `65504.0` (`fp16`) to `+inf`: `65504 * 2^-8 = 255.875 -> 256.0`, and `256 / 2^-8 = 65536 > 65504`.
  - `_f32_to_e8m0_rceil(x)` returning `255` (`NaN`) for `x > 2^127`: matches OCP MX non-saturating E8M0 spec and PTX `cvt.rp.ue8m0x2.f32`.
  - Single-level `NVFP4` (`per_tensor_scale=None`) saturating values `> 448 * 6 = 2688`: inherent to UE4M3 block scale range without a global scale.
  - `quantize_affine(..., output_dtype=torch.int4)` raising `NotImplementedError`: `torch.int4` is a PyTorch shell dtype with no `.to()` cast; callers pass `torch.int8` with `quant_min=-8, quant_max=7`.

## What 256-bit Arb added

- **Zero unique defect discoveries (`arb_unique_findings = 0`).** An Arb reference was evaluated for F3, F6 and F7, and matched `float64`. The other findings were never compared against Arb and do not need it.
- **Exhaustive double-rounding verification:** Across all `128,768` `fp16`/`bf16` inputs to `amax_to_scale` (`e4m3fn` and `e5m2`), 256-bit Arb verified **`0` double-rounding disagreements** and **`0` undecided half-ULP ties** between `fp32(fp64(fmax) / fp64(amax))` and exact nearest-even `fp32(arb(fmax) / arb(amax))`.
- **Exact MX `RCEIL` boundary verification:** Across `7,035` `fp32` boundary points (`max_pos * 2^k ± 3 ULP` across 5 MX formats), 256-bit Arb confirmed **`0` exponent mismatches** despite `fp32(1.0 / max_pos)` rounding up.
- **Continuum range (weaker than Round 1 claimed):** Arb encloses `fmax / x` over 168 octaves of `[1e-12, 3.4028235e38]`, giving `[1.317e-36, 4.480e14]` for `e4m3fn` and `[1.685e-34, 5.734e16]` for `e5m2`. The function is monotone, so evaluating its two endpoints gives the same result. The relative-error bound `5.9605e-8` is the standard rounding-model constant `2^-53 + 2^-24 + 2^-77`, computed without reference to the interval. Neither is a guarantee that only Arb can provide.

## Reproduce

```bash
PYTHONPATH=/tmp/torchao_audit:. .venv/bin/python -m experiments.eml_certify_torchao.run_audit
PYTHONPATH=/tmp/torchao_audit uv run --python .venv/bin/python --with pytest pytest -q tests/test_eml_certify_torchao.py
PYTHONPATH=/tmp/torchao_audit .venv/bin/python experiments/eml_certify_torchao/repros/f1_float8_zero_and_fp16_scale_nan.py
```

Each standalone repro computes in `< 0.05 s`; total wall time per fresh Python subprocess is `~4.5 s` on this machine due to `import torch` + `import torchao` startup overhead.
