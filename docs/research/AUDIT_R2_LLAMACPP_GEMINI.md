# Round 2 adversarial audit (Gemini) of the `llama.cpp` `eml-certify` findings

**Audited:** [`EML_CERTIFY_LLAMACPP_AUDIT.md`](EML_CERTIFY_LLAMACPP_AUDIT.md) (Claude, Round 1), against upstream `ggml-org/llama.cpp` at `b95d4dc4cb72b8a12559b8a853e03345957bcd19` (`/tmp/llamacpp_audit`, clean checkout verified on 28 December 2026).
**Data:** [`AUDIT_R2_LLAMACPP_GEMINI.json`](AUDIT_R2_LLAMACPP_GEMINI.json). **Tests:** [`test_eml_certify_llamacpp.py`](../../tests/test_eml_certify_llamacpp.py).

## Verdict: `PASS_WITH_SURGICAL_CORRECTIONS`

Round 1's engineering hygiene is strong: the C harness (`experiments/eml_certify_llamacpp/harness.cpp`) wraps unmodified upstream `ggml` and `ggml-cpu` with no altered math (only a disclosed `q8_1` dequantizer used strictly for the `vec_dot` exact comparison), all 6 standalone repros reproduce cleanly, every cited upstream `file:line` matches literally, and all upstream GitHub issue/PR numbers check out.

However, adversarial falsification catches **one false positive (`F4`)**, **one missed affected format (`Q5_K` in `F1`)**, **one witness nuance in `Qwen3.5-9B` (`F1`)**, and **one missed imatrix path (`Q3_K` in `F5`)**:

| Classification | Count | Findings |
|---|---|---|
| `CONFIRMED_PR_WORTHY_UNREPORTED` | 1 | **F1** (`Q6_K`, `Q5_K`, `Q4_K` fp16 block-scale `d` underflow; expanded in R2 to include `Q5_K`) |
| `CONFIRMED_ALREADY_TRACKED` | 3 | **F2** (PRs `#21652`, `#22571`), **F3** (PR `#34819`; closed `#23759`), **F6** (issue `#34497`) |
| `CONFIRMED_REAL_LOW_SEVERITY` | 1 | **F5** (`Q3_K` ref+imatrix & `Q6_K` ref NaN-swallowing on `> 1e18` weights defeating `ggml_validate_row_data`) |
| `DOWNGRADED_NOT_A_BUG` | 1 | **F4** (`ggml_norm` constant row is standard IEEE-754 fp32 `sum/n` rounding at the `var = 0` singularity) |

## The one PR-worthy unreported defect: F1

**F1: `Q6_K`, `Q5_K`, and `Q4_K` underflow fp16 super-block scale `d` while sub-scales have headroom (`ggml/src/ggml-quants.c:1911-1914`, `:1513-1514`, `:1700-1701`, and imatrix paths `:2018`, `:1610-1611`, `:1819-1820`).**

- **Root cause verified:** This is a super-block scale packing bug (not a `make_qx_quants` / `make_qkx2_quants` math error). `quantize_row_q6_K_ref` unconditionally sets `iscale = -128.f / max_scale` and stores `y[i].d = GGML_FP32_TO_FP16(1/iscale)`, forcing `|d| ≈ max|w| / 4096`. Below `max|w| ≈ 4096 × 2^-25 = 1.22e-4`, `y[i].d` rounds to `0.0` in fp16 and erases all 256 weights — even though `scales[ib]` is a signed 8-bit integer and fixing `d = 2^-24` with smaller integer sub-scales encodes the exact same block (valid under `ggml_validate_row_data` and decoded by upstream's unmodified `dequantize_row_q6_K`) at `2.0%` (`1e-4`), `3.2%` (`1e-5`), and `7.1%` (`5e-6`) relative RMS error.
- **R2 expansion — `Q5_K` missed in Round 1:** Round 1 omitted `Q5_K` (`GGML_TYPE_Q5_K = 13`) from `WEIGHT_TYPES`. Inspecting `quantize_row_q5_K_ref` (`:1700-1701`) and `quantize_row_q5_K_impl` (`:1819-1820`) reveals the **exact same `d`-underflows-before-`dmin` bug as `Q4_K`**, triggering even earlier (`max|w| ≈ 3e-5` because `max_scale ≈ range / 31` is divided by `63`, while `dmin = max_min / 63` is not divided by `31`). On the probe block, `Q5_K` hits **`252%` rel RMS at `2e-5`** and **`298%` rel RMS at `1e-5`** (ref and imatrix), collapsing every 32-weight group to the negative offset `-m1`.
- **R2 witness provenance check (`Qwen3.5-9B`):** Independently re-ran `scan_checkpoint.py` and inspected the exact rows of `/home/sachmeet/Documents/Kartar/AgenticOS/models/qwen3.5-9b/model.safetensors-00001-of-00004.safetensors` (`model.language_model.embed_tokens.weight`, `[248320, 4096]`, BF16, `10,305,536` shard super-blocks):
  - **Row `107517`** (`16` super-blocks, `max|w| = 1.389e-5`): upstream `Q6_K` erases all `4,096` weights (`rel_rms = 1.0000`), whereas hand-encoded `Q6_K` achieves **`0.0237`** (`2.37%`). Meanwhile upstream `Q4_K` hits **`1.2301`** (`123%`) and `Q5_K` hits **`1.5697`** (`157%`) — both worse than all zeros on a real checkpoint row (`Q2_K` achieves `0.1063`).
  - **Row `233708`** (`16` super-blocks, `max|w| = 5.674e-5`): upstream `Q6_K` erases all `4,096` weights (`rel_rms = 1.0000`), whereas hand-encoded `Q6_K` achieves **`0.0179`** (`1.79%`) (`Q5_K`: `0.0185`, `Q4_K`: `0.0631`, `Q2_K`: `0.0718`).
  - **Row `178519`** (`16` super-blocks, `max|w| = 6.426e-8`): sits near the fp16 subnormal floor (`2^-24 = 5.96e-8`). Upstream `Q6_K`, `Q5_K`, `Q4_K`, `Q2_K`, and `encode_q6_K` all output zeros here. Round 1's "48 erased by Q6_K; 16 by Q4_K and Q2_K" has been sharpened to **32 genuinely recoverable super-blocks (rows `107517`, `233708`) + 16 floor-limited super-blocks (row `178519`)**.
- **Independent duplicate search:** Confirmed unreported across `ggml-org/llama.cpp` issues and PRs (`q6_K` underflow/scale/zero, `GROUP_MAX_EPS`, `make_qx_quants`, `quantize_row_q6_K`, `q4_K dmin`). PR `#34255` checks finiteness/determinism only; closed `#7313` raised `GROUP_MAX_EPS` to avoid NaN; open `#12557` does not address fp16 `d` underflow.

## Verdict per finding (`F1`–`F6`)

| ID | R2 Classification | Upstream file:line verified | Independent duplicate check | R2 Audit Verdict |
|---|---|---|---|---|
| **F1** | `CONFIRMED_PR_WORTHY_UNREPORTED` | `ggml-quants.c:1911-1914`, `:1904`, `:2018`, `:1513-1514`, `:1700-1701` (added), `:5603` | Unreported (`#34255` finiteness-only; `#7313` closed NaN fix) | Real, clean zero-format-change fix; expanded to `Q5_K` and sharpened `Qwen3.5-9B` provenance to 32 recoverable super-blocks. |
| **F2** | `CONFIRMED_ALREADY_TRACKED` | `arch/x86/quants.c:452`, `:968`, `:1378`; `ggml-quants.c:330` | Open PRs `#21652` (NaN PPL on Mistral-Small-4 `ffn_down=q4_1`) & `#22571` (BF16 `s`) | Confirmed medium severity, reproduced across native/scalar/generic; already tracked upstream. |
| **F3** | `CONFIRMED_ALREADY_TRACKED` | `unary-ops.cpp:76-78`, `:23-25` | Open PR `#34819`; earlier closed PR `#23759` | Confirmed low severity (`expf(x) - 1.0f` vs `expm1f`); already tracked upstream. |
| **F4** | `DOWNGRADED_NOT_A_BUG` | `ops.cpp:4186-4188`, `:4198-4202`; `vec.h:1694-1700` | Related CUDA NaN issue `#30171` closed WONTFIX by `JohannesGaessler` | **Downgraded to not a bug.** Standard IEEE-754 fp32 `sum/n` rounding at the discontinuous `var = 0` LayerNorm singularity. |
| **F5** | `CONFIRMED_REAL_LOW_SEVERITY` | `ggml-quants.c:675-677`, `:725-727`, `:1896-1905`, `:5603` (plus `q3_K_impl:1378-1398`) | Unreported across issues & PRs | Real NaN-swallowing bug defeating `ggml_validate_row_data` (also affects `Q3_K` imatrix), but very low severity (`|w| > 1e18` only in corrupt checkpoints). |
| **F6** | `CONFIRMED_ALREADY_TRACKED` | `ops.cpp:6398-6407`, `:6562`; `ggml-cuda/rope.cu:114` | Open issue `#34497` (`0.0931` drift at 1M context + CPU/CUDA mismatch) | Confirmed low severity; already tracked upstream. |

## Why F4 is downgraded (`DOWNGRADED_NOT_A_BUG`)

1. **Matches textbook IEEE-754 fp32 LayerNorm:** On `768 × 1000.1f`, plain NumPy fp32 LayerNorm (`x.mean()`, `((x - m)**2).mean()`) produces the **exact same** nonzero outputs as `ggml_norm`: **`0.019297`** (`eps=1e-5`) and **`0.999866`** (`eps=1e-12`). Across 4,000 random log-uniform constants at `n = 768`, NumPy fp32 exceeds `1e-3` on **4.5× more** constants than `ggml_norm` (`936/4,000` vs `208/4,000` at `eps=1e-5`; `2,186/4,000` vs `478/4,000` at `eps=1e-12`), because `ggml_vec_sum_f32` already accumulates the sum in `double` (`ggml_float`) before casting `*s = (float)sum`.
2. **Mathematical discontinuity at `var = 0`:** Any 1-ULP rounding error `δ` in `mean` on a constant row gives `x_i - mean = δ`, `var = δ²`, and `y_i = δ / sqrt(δ² + eps) → ±1` whenever `eps ≪ δ²`. PyTorch returns `0` only because its CPU LayerNorm uses Welford / `double` mean division.
3. **Explicit upstream WONTFIX precedent:** Issue `#30171` reported the strictly more severe CUDA **all-NaN** failure on constant rows and was closed by maintainer `JohannesGaessler` with: *"I'm not seeing any mention of a concrete use case where the implementation on master is actually causing problems."* (We keep the minor factual correction that `#30171` misstated that CPU always returns zeros.)

## Baselines, Arb honesty, and unary LUTs

- **20-seed `randn` baseline:** Independently re-verified (`F1: 0/20`, `F2: 0/20`, `F3: 0/20` by `test-backend-ops` NMSE `1e-7` / `20/20` by `np.allclose`, `F4: 0/20`, `F5: 0/20`, `F6: 2/20`; scaled `randn` hits `20/20` for `F1`, `F2`, `F6`).
- **`float64` vs 256-bit Arb (`arb_unique_findings = 0`):** Confirmed completely honest. Both `float64` and `Arb` flag all 5 confirmed defects (and F4). The `590` last-bit rounding differences (`128` bf16 each for `gelu`, `gelu_quick`, `silu`, `gelu_erf` + `78` fp32 `sigmoid`) are genuine double-rounding midpoints (e.g., `silu(2^-133)` in bf16 where `f64` rounds `e^-x → 1.0`, and `sigmoid(-1.448e-5)` in fp32), and none changes any pass/fail verdict. The Arb continuum proof on `ggml_v_expf` (`vec.h:1287-1323`, `≤ 1.1245 ulp` over `|b| ≤ ln(2)/2 + 1e-6`, excluding fp32 rounding) is mathematically sound and accurately scoped.
- **Unary LUTs (`gelu`, `silu`, `gelu_quick`, `gelu_erf`, `fp16`/`bf16`):**
  - `fp16` and `bf16` conversions (`65,536` patterns + midpoints + 2M random): `0` errors across ref and AVX2/F16C paths.
  - `gelu` fp32 uses `ggml_table_gelu_f16` by design (`#define GGML_GELU_FP16`, `vec.h:46`), with max abs error `9.735e-4` at `x = 3.3809` (`8,399/120,056` outside PyTorch fp32 tolerance) — already disclosed as intentional.
  - `silu`, `gelu_quick`, `exp`, `tanh`, `sigmoid`, `elu`, `softplus` in fp32 all pass cleanly (max rel err `≤ 7.6e-7` for `|y| > 1e-6`).
  - **R2 unary note (`gelu_erf`):** `vec.h:1015` switches from `0.5*x*(1 + erff(x/sqrt(2)))` to `0.5*x*erfcf(-x/sqrt(2))` at `x < -5.5f`. Right at `x = -5.5`, cancellation gives `56.9%` relative error (`-1.639e-7` vs exact `-1.044e-7`), though absolute error is `5.95e-8` (far below `atol = 1e-5`), so it legitimately passes.

## Surgical fixes applied in Round 2

1. Updated [`EML_CERTIFY_LLAMACPP_AUDIT.md`](EML_CERTIFY_LLAMACPP_AUDIT.md), [`EML_CERTIFY_LLAMACPP_AUDIT.json`](EML_CERTIFY_LLAMACPP_AUDIT.json), and [`run_audit.py`](../../experiments/eml_certify_llamacpp/run_audit.py):
   - Downgraded **F4** to `DOWNGRADED_NOT_A_BUG` (`confirmed_defects = 5`, `appear_unreported = 2`).
   - Added `r2_classification` per finding and R2 breakdown fields in `totals`.
   - Expanded **F1** to include `Q5_K` (`ggml-quants.c:1700-1701`, `:1819-1820`), added `"q5_K": 13` to [`common.py`](../../experiments/eml_certify_llamacpp/common.py), and refined `Qwen3.5-9B` provenance (`32` recoverable super-blocks in rows `107517`/`233708`, `16` floor-limited in row `178519`).
   - Corrected **F5** to note `Q3_K` imatrix also silently zeroes `1e20` weights, tightened `q8_0` rounding delta (`4.08e-6` -> `at most 4.1e-6`), clarified closed PR `#29817` scope (`make_qkx3_quants` imatrix), and noted the `gelu_erf` `x = -5.5` cutoff.
2. Added 4 adversarial regression tests to [`tests/test_eml_certify_llamacpp.py`](../../tests/test_eml_certify_llamacpp.py) (`24/24` PASS in both `pytest` and `unittest`).
