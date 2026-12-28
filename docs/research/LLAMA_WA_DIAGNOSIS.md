# `Llama-3.1-8B` Weight-vs-Activation `Log8` Loss Diagnosis

- **Date:** 26 December 2026
- **Pre-Registration:** [LLAMA_WA_DIAGNOSIS_PREREGISTRATION.md](LLAMA_WA_DIAGNOSIS_PREREGISTRATION.md) (locked prior to GPU spend; `fresh_v3.jsonl` remains **100% untouched**)
- **Raw Machine-Readable Ledger:** [LLAMA_WA_DIAGNOSIS.json](LLAMA_WA_DIAGNOSIS.json)
- **Runner, Launcher & Unit Tests:** [run_llama_wa_diagnosis.py](../../experiments/log8_7b_heldout/run_llama_wa_diagnosis.py) · [launch_block_gap_runpod.py](../../experiments/log8_7b_heldout/launch_block_gap_runpod.py) (`--phase wa_diag`) · [test_llama_wa_diagnosis.py](../../tests/test_llama_wa_diagnosis.py) (`7/7` PASS)
- **Execution & Accounting:**
  - **Attempt 1 (halted on anchor gate):** SECURE `NVIDIA A40` pod `18zqpz1nnl4r0h` (`$0.59/hr`, `1m 56s`, `~$0.02`, terminated) — halted cleanly (`exit code 4`) on `-0.003691` anchor diff before any `W_only`/`A_only`/`FP8`/`Qwen` arm ran.
  - **Attempt 2 (completed cleanly):** SECURE `NVIDIA A40` pod `n9dycvb1zcgd6h` (`$0.59/hr`, `5m 23s` wall / `232.17 s` eval, `~$0.053`, verified terminated, `0` active pods). Total combined spend: **`~$0.07`**.
- **Scope & Prior Art:** Simulated float-hook evaluation (`WAHookBlock`, matching Phase 1's `hooks_equiv` bit-for-bit, with `backend.host_rotary(model)` enabled for every arm). **Verdict scope: decoder only** (`lm_head` is outside the primary `W+A`, `W_only`, and `A_only` arms). Post-RoPE centered attention `Q, K − K[0], V` products are fixed under **activations (`A`, `"attn"` site)**. Prior art: **LogART (ICLR 2026)** already publishes learnable rounding for logarithmic formats.

---

## 1. Locked Pre-Registered Verdict

> **PRIMARY VERDICT (`Llama-3.1-8B`, `Log8`, decoder-only, `cal_eval_64`, `n = 64`):** **`ACTIVATIONS_DOMINATE`**
>
> - `A_only − BF16` = **`+0.011616 [+0.007379, +0.016004]`** (resolved above `0`)
> - `W_only − BF16` = **`+0.005716 [+0.003199, +0.008453]`** (still a resolved nonzero cost on Llama)
> - `W_only − A_only` = **`-0.005900 [-0.010687, -0.001263]`** (95% CI strictly `< 0`, i.e., activations cost more than weights)
> - **Margin disclosure:** Across all three triples, the upper 95% bounds on `W_only − A_only` are close to zero: **`-0.001263`** (`Llama Log8`), **`-0.000296`** (`Llama FP8-E4M3`), and **`-0.000438`** (`Qwen Log8`). The evidence supports **"activations cost more than weights"** — **not** "activations cause almost all the loss" (decoder weights still incur a resolved `+0.005716` on Llama).
> - **Pre-registered action:** **Do NOT build AdaRound/GPTQ/LogART-style weight rounding for `Llama-3.1-8B` `Log8`.**

The same decoder-only verdict (**`ACTIVATIONS_DOMINATE`**) held across **all three** evaluated triples (`Llama-3.1-8B` `Log8`, `Llama-3.1-8B` `FP8-E4M3`, and `Qwen2.5-7B` smoothed `Log8`).

---

## 2. Hard Anchor Gate & Numerical Sensitivity Checks

| Check (`Llama-3.1-8B`) | Docs | Mean Diff | SD | Max Abs Per-Doc Diff | Status / Interpretation |
|---|---:|---:|---:|---:|---|
| Dedicated Phase-1-batched `hooks_equiv` anchor (`cal_eval_32`, `tol = 5e-4`) | 32 | `0.000000` | `0.000000` | **`0.000000`** | **PASS (bit-exact vs Phase 1)** |
| **Rotary-source sensitivity (Attempt 1 CUDA vs Attempt 2 CPU `host_rotary`, `log8_wa[0::2]`)** | 32 | **`-0.003691`** *(SE `0.0021`)* | **`0.0121`** | **`0.0244`** | **Actual numerical sensitivity** (last-digit `cos/sin` flips amplified by `Log8` steps) |
| Batch-grouping sensitivity: `BF16` (`even_then_odd` minus natural batching, reporting-only) | 64 | `0.000000` | `0.000000` | `0.000000` | Batch grouping has zero effect on this GPU (`0/64` nonzero) |
| Batch-grouping sensitivity: `log8_wa` (`even_then_odd` minus natural batching, reporting-only) | 64 | `0.000000` | `0.000000` | `0.000000` | Batch grouping has zero effect on this GPU (`0/64` nonzero) |
| Batch-grouping sensitivity: `log8_wa[0::2]` minus dedicated `anchor_32` (reporting-only) | 32 | `0.000000` | `0.000000` | `0.000000` | Batch grouping has zero effect on this GPU (`0/32` nonzero) |
| Reporting-only `BF16` harness vs Phase 1 HF `BF16` (`1.997635`) | 64 | `+0.000019` | — | — | `1.997654` vs `1.997635` |
| Reporting-only Qwen `BF16` harness vs Option A `option_a_bf16_check` (`1.587315`) | 64 | `+0.000494` | — | — | `1.587809` vs `1.587315` |

**Diagnosis of Attempt 1 & sensitivity caveat:** The regrouping rows show only that batch grouping has `0.000000` effect on this GPU — **not** that the overall numerical noise floor is zero. The actual numerical sensitivity measurement is Attempt 1 vs Attempt 2: changing only the source of RoPE `cos/sin` (CUDA libm vs CPU `backend.host_rotary`) moved `Log8 W+A` by **SD `0.0121` per doc** and **`-0.003691` in the mean (SE `0.0021`)**, while enabling `host_rotary` restored exact `0.000000` per-doc reproduction of Phase 1 `hooks_equiv` across all 32 docs. Independent CPU perturbation checks (`t140`, Qwen2.5-0.5B, 32 docs, FP32 arithmetic) support the mechanism (one seed; run ended before the repeats): random 1-ULP changes to `cos/sin` left unquantized NLL unchanged to 5 decimals while moving `Log8 W+A` by SD `0.023` per doc. Independent per-doc noise is already reflected inside paired bootstrap CIs, so the paired CIs stand, but single-run differences of a few thousandths should be interpreted with this caveat (and future close calls can average multiple tiny-perturbation runs per arm).

**Peak VRAM verification:** Clearing `float_w_cache` on format transition (`log8` → `fp8_e4m3`) kept peak VRAM safely inside the 45 GiB A40 budget (`28.50 GiB` for decoder `log8` arms, `38.90 GiB` on `log8_w_lm_head`, dropping back to `30.94 GiB` on `fp8_wa` and `27.90 GiB` on `Qwen2.5-7B`).

---

## 3. Primary & Comparison Triples (`cal_eval_64`, `n = 64`, Raw Deltas Only)

All deltas are paired per-document differences with `10,000`-resample bootstrap 95% CIs (no percentages of the gap, since `W` and `A` effects need not be additive).

| Model & Format (Decoder-Only) | `BF16` Mean | `W+A − BF16` | `W_only − BF16` | `A_only − BF16` | `W_only − A_only` | `(W+A) − W_only` | `(W+A) − A_only` | Verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| **`Llama-3.1-8B` `Log8` (Primary, unsmoothed)** | `1.997654` | `+0.016980` `[+0.011307, +0.023309]` | `+0.005716` `[+0.003199, +0.008453]` | **`+0.011616`** `[+0.007379, +0.016004]` | **`-0.005900`** `[-0.010687, -0.001263]` | `+0.011264` `[+0.006575, +0.016204]` | `+0.005364` `[-0.000687, +0.011472]` | **`ACTIVATIONS_DOMINATE`** |
| `Llama-3.1-8B` `FP8-E4M3` (unsmoothed, centered) | `1.997654` | `+0.013630` `[+0.008849, +0.018478]` | `+0.005562` `[+0.003210, +0.007803]` | **`+0.010407`** `[+0.006081, +0.014678]` | **`-0.004845`** `[-0.009169, -0.000296]` | `+0.008068` `[+0.003452, +0.012754]` | `+0.003223` `[-0.001945, +0.008358]` | **`ACTIVATIONS_DOMINATE`** |
| `Qwen2.5-7B` `Log8` (dec+head smoothed `α=0.5`) | `1.587809` | `+0.007450` `[+0.001695, +0.012610]` | `+0.000512` `[-0.002419, +0.003336]` | **`+0.005852`** `[+0.001695, +0.009830]` | **`-0.005340`** `[-0.010249, -0.000438]` | `+0.006938` `[+0.002577, +0.010728]` | `+0.001598` `[-0.004067, +0.007078]` | **`ACTIVATIONS_DOMINATE`** |

### Direct `Log8` minus `FP8-E4M3` Comparison on `Llama-3.1-8B` (Same `64` Docs, Paired 95% CIs)

| Arm Pair (`Llama-3.1-8B`, `n = 64`) | `Log8 − FP8-E4M3` Mean | 95% Paired Bootstrap CI | Status |
|---|---:|---:|---|
| `log8_wa − fp8_wa` | `+0.003350` | `[-0.003323, +0.009975]` | **Unresolved** (crosses `0`) |
| `log8_w_only − fp8_w_only` | `+0.000154` | `[-0.003238, +0.003773]` | **Unresolved** (crosses `0`) |
| `log8_a_only − fp8_a_only` | `+0.001209` | `[-0.004398, +0.007071]` | **Unresolved** (crosses `0`) |

Key observations from the primary and comparison triples:
1. All three direct `Log8 − FP8-E4M3` contrasts on `Llama-3.1-8B` are **statistically unresolved** (every 95% CI crosses `0`), and both formats exhibit the exact same activation-heavier pattern (`A_only > W_only`). That points to a **general 8-bit quantization limit**, not a `Log8`-specific weakness.
2. On `Qwen2.5-7B` after `SmoothQuant α=0.5` (decoder + head), decoder weight-only `Log8` loss is statistically indistinguishable from zero (`+0.000512 [-0.002419, +0.003336]`), while activation-only loss is `+0.005852 [+0.001695, +0.009830]`.

---

## 4. Exploratory Site Splits on `Llama-3.1-8B` `Log8` (Non-Decisional, Raw Deltas Only)

Six exploratory single-site arms (not adjusted for multiple comparisons; reported strictly to guide future activation-side hypotheses, not for headline claims):

| Exploratory Arm (Single Site Quantized) | Mean NLL | `site − BF16` (95% CI) | `(W+A) − site` (95% CI) |
|---|---:|---:|---:|
| **`log8_a_attn`** (`q/k/v/o` inputs + centered post-RoPE `Q, K, V`) | `2.005773` | **`+0.008120`** `[+0.004655, +0.011531]` | `+0.008861` `[+0.003953, +0.014049]` |
| `log8_w_mlp` (`gate/up/down` weights) | `2.002037` | `+0.004383` `[+0.002221, +0.006798]` | `+0.012597` `[+0.007419, +0.018065]` |
| `log8_a_mlp` (`gate/up/down` inputs) | `2.000618` | `+0.002964` `[+0.000618, +0.005326]` | `+0.014016` `[+0.008454, +0.019911]` |
| `log8_w_lm_head` (`lm_head` weight, outside primary `W+A`) | `1.999782` | `+0.002128` `[+0.001011, +0.003201]` | `+0.014853` `[+0.009172, +0.021170]` |
| `log8_w_attn` (`q/k/v/o` weights) | `1.998897` | `+0.001243` `[-0.000555, +0.003149]` | `+0.015737` `[+0.010301, +0.021887]` |
| `log8_a_lm_head` (`lm_head` input, outside primary `W+A`) | `1.998181` | `+0.000528` `[-0.000440, +0.001476]` | `+0.016453` `[+0.010834, +0.022661]` |

Exploratory pointers (**hypotheses only**, untested in isolation):
- Inside activations, **`log8_a_attn` (`+0.008120`)** is the largest single contributor (larger than `log8_a_mlp` `+0.002964`), pointing at either attention projection inputs (`q/k/v/o`) or post-RoPE `Q, K, V` products.
- **Unverified hypothesis for Option A on Llama:** Outside the decoder, `log8_w_lm_head` (`+0.002128 [+0.001011, +0.003201]`) is larger than `log8_a_lm_head` (`+0.000528 [-0.000440, +0.001476]`). One hypothesis that fits the data (not yet directly verified in exact integer `Block`) is that Llama's `lm_head` loss comes primarily from `lm_head` weights rather than input activations, which would explain why Option A's activation-side smoothing of `model.norm → lm_head` was unresolved on Llama while Phase 1's float `lm_head` helped.

---

## 5. Next Steps (Awaiting Founder Decision)

1. **Do NOT build weight rounding (AdaRound/GPTQ/LogART) for `Llama-3.1-8B` `Log8`.**
2. **Recommendation (`t140` + `t10d`):** **Close the `Log8` accuracy investigation here and write it up** — both `Log8` and `FP8-E4M3` share the same unresolved, activation-heavier 8-bit behavior on `Llama-3.1-8B`, and `Qwen2.5-7B` with decoder+head smoothing is already near-BF16. Keep `fresh_v3.jsonl` locked and untouched, and do **not** launch any activation-side GPU run without an explicit new founder decision.
