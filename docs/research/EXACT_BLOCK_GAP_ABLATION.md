# Direction A — Exact-Integer `Block` Accuracy Gap Ablation (Phase 1 Report)

- **Date:** 26 December 2026
- **Pre-Registration (Locked Before GPU Run, Commit `0480a52`):** [EXACT_BLOCK_GAP_ABLATION_PREREGISTRATION.md](EXACT_BLOCK_GAP_ABLATION_PREREGISTRATION.md)
- **Raw Machine-Readable Ledger:** [EXACT_BLOCK_GAP_ABLATION.json](EXACT_BLOCK_GAP_ABLATION.json) · **A40 Dot-Kernel Micro-Probe:** [EXACT_BLOCK_DOTS_PROBE.json](EXACT_BLOCK_DOTS_PROBE.json)
- **Code & Unit Tests:** [run_block_gap_ablation.py](../../experiments/log8_7b_heldout/run_block_gap_ablation.py) · [launch_block_gap_runpod.py](../../experiments/log8_7b_heldout/launch_block_gap_runpod.py) · [test_block_gap_ablation.py](../../tests/test_block_gap_ablation.py) (`10/10` PASS)
- **Hardware & Billing:** RunPod SECURE `NVIDIA A40` (`48 GB`, pod `2259qyp3ov3ork`, `$0.59/hr`, `4,287.75 s` = `1h 11m 28s` runner / `1h 13m 01s` total pod wall time ≈ **`~$0.72`**, plus `~$0.01` `57 s` probe & `~$0.40` halted Attempt 1). Verified terminated: **`0` active RunPod pods**.
- **Confirmation Split Hygiene:** `fresh_v3.jsonl` (SHA-256 `34304e61f8be810703d1ef3ce77efd754b3256db1e2c3cad6b3536d9040e9b5a`, frozen before Phase 1) remains **100% untouched**. All Phase 1 diagnosis used strictly disjoint splits of `calibration_v1.jsonl` (`cal_fit = cal[0::2]` for `SmoothQuant α=0.5` fitting; `cal_eval_32 = cal[1::4]` for unsmoothed arms; `cal_eval_64 = cal[1::2]` for `BF16` and all smoothed arms).

---

## 1. Executive Verdict

Phase 1 cleanly diagnosed **both** regimes of the exact-integer `r1_full_block_log8.Block("center8")` vs simulated floating-point `hooks_equiv` accuracy gap across `Qwen2.5-7B` and `Llama-3.1-8B` (negative control):

1. **Unsmoothed `Qwen2.5-7B` (`cal_eval_32`, gap = `+0.044734` nats):**
   - The gap is driven by a strong interaction between **`Q14` integer dot-product right-shift truncation** (`c8_dots_float`: **`59.36%`** recovery, `-0.026554` `[-0.037009, -0.016411]`; reverse `add_dots_int`: **`+0.024273`** `[+0.017765, +0.030861]`) and **3-round `Block.norm`** (`c8_norm_float`: **`54.54%`** recovery, `-0.024399`), plus a consistent **`~0.010–0.012` nat** contribution from integer `final_norm + lm_head` (`c8_lm_head_float`: `27.60%`, `-0.012345`; reverse `add_lm_head_int`: `+0.009923`). `SwiGLU` and softmax `P` are **not** culprits (restoring either to float slightly worsened unsmoothed Qwen by `+0.0079` / `+0.0103`).
   - Existing zero-extra-byte 1-round integer norm **`c8_norm_wide`** recovered **`50.81%`** (`-0.022729` `[-0.032121, -0.013734]`, capturing `93.2%` of full BF16 `RMSNorm`), technically clearing the unsmoothed Phase 1 buildable gate (`PHASE2_CONFIRM_BUILDABLE_FIX`). **However**, `c8_norm_wide` alone still leaves unsmoothed Qwen at `+0.024723 [+0.018143, +0.031106]` vs BF16, **worsens** smoothed Qwen (`+0.006887 [+0.002039, +0.012003]`, `WORSE`), and trends slightly worse on `Llama-3.1-8B` (`+0.005615 [-0.001867, +0.013081]`, `UNRESOLVED`). Therefore **`c8_norm_wide` is NOT a universal cross-model fix** and should NOT be sent to Phase 2 alone.
2. **Smoothed `Qwen2.5-7B` (`SmoothQuant α = 0.5` fit strictly on disjoint `cal_fit`, scored on ALL `64` odd docs `cal_eval_64`):**
   - Exact-integer `smooth_center8_exact` dropped to **`+0.012873 [+0.006776, +0.018866]` vs BF16** (note: `cal_eval_64` appears slightly easier than earlier held-out sets where smoothed Qwen sat near `+0.020`, so this does not guarantee `< +0.020` upper CI on `fresh_v3`).
   - The exact `Block − hooks` gap shrank to **`+0.005612 [-0.000602, +0.011703]`** on `cal_eval_64` (**`+0.004630 [-0.003383, +0.012506]`** on the exact same `32`-doc slice vs `+0.044734 [+0.033591, +0.055931]` unsmoothed). Because its 95% CI crosses zero, smoothed-regime gap recovery percentages are not a usable denominator and we report direct NLL changes below.
   - **`Q14` dot truncation showed no resolved effect after smoothing:** `smooth_c8_dots_float` changed NLL by `-0.000318 [-0.005639, +0.005325]` (`UNRESOLVED`, CI `≈ ±0.0055`).
   - **`RMSNorm` changes hurt after smoothing:** Both `smooth_c8_norm_wide` (`+0.006887 [+0.002039, +0.012003]`, `WORSE`) and `smooth_c8_norm_float` (`+0.008666 [+0.004554, +0.012822]`, `WORSE`) degraded smoothed Qwen.
   - **Only tested component with a resolved gain in smoothed Qwen (`final_norm + lm_head`, untouched by `qat_log8.smooth_channels`):**
     - **`smooth_c8_lm_head_float`** reduced NLL directly by **`-0.008042 [-0.010794, -0.005307]`** (`IMPROVED`), landing at **`+0.004832 [-0.000655, +0.010138]` vs BF16** (95% CI crossing zero; even lower than `smooth_hooks_equiv` `1.594810`, `+0.007261`). Because this arm switches `final_norm` and `lm_head` together, this does not separate `final_norm` from `lm_head` alone.
     - Pre-registered smoothed verdict: **`DESIGN_INTEGER_FIX_BEFORE_PHASE2`** (because `smooth_c8_lm_head_float` is a BF16 diagnostic locator, not a zero-multiplier integer fix).
3. **`Llama-3.1-8B` Negative Control (`cal_eval_32`, 32 docs):**
   - Exact-integer `center8_exact` (`1.997407`, `+0.017955 [+0.009728, +0.027035]` vs BF16) slightly edged simulated `hooks_equiv` (`2.001228`, `+0.021776`) by `-0.003821` nats (`STOP_NO_50PCT_LOCATOR`, confirming Llama has no positive `Block − hooks` gap).
   - **Yet `c8_lm_head_float` (`final_norm + lm_head`) was again the only tested arm with a resolved gain on Llama** (`-0.003905 [-0.006055, -0.001817]`, `IMPROVED`), bringing Llama down to `+0.014050 [+0.005910, +0.022723]` vs BF16.

**Cross-Model Synthesis (`t140`-Audited):** Across **all three** regimes (`Qwen` unsmoothed, `Qwen` smoothed, `Llama`), **`final_norm + lm_head`** is the **only tested component with a resolved gain in all three regimes** (`-0.01235`, `-0.00804`, `-0.00391` nats, all 95% CIs strictly `< 0`). Do **NOT** spend frozen `fresh_v3` on the unchanged configuration. First test **Option A** (extending zero-extra-byte, zero-RTL offline `SmoothQuant α=0.5` to `body.norm → lm_head`, verifying function-preservation in BF16 and untied embeddings on both pinned checkpoints) on `cal_fit` → `cal_eval_64` for both models before touching `fresh_v3`.

---

## 2. Full Phase 1 Quantitative Tables

### 2.1 `Qwen2.5-7B` — Unsmoothed Regime (`cal_eval_32`, 32 docs; `BF16 = 1.542897`)

Baseline `center8_exact = 1.590349` (`+0.047452` vs BF16); Floor `hooks_equiv = 1.545615` (`+0.002718` vs BF16); Exact `Block − hooks` gap = **`0.044734` nats**.

| Arm (`cal_eval_32`) | Type | Mean NLL | Δ vs BF16 `[95% CI]` | Δ vs `center8_exact` `[95% CI]` | Gap Recovery | Status |
|---|---|---:|---:|---:|---:|---|
| `center8_exact` | Baseline | `1.590349` | `+0.047452 [+0.03791, +0.05718]` | `0.000000` | `0.0%` | Baseline |
| **`c8_norm_wide`** | **Buildable Int (`0` B)** | **`1.567619`** | **`+0.024723 [+0.01814, +0.03111]`** | **`-0.022729 [-0.03212, -0.01373]`** | **`50.81%`** | **`IMPROVED`** |
| `c8_dots_float` | Float Locator | `1.563795` | `+0.020898 [+0.01390, +0.02808]` | `-0.026554 [-0.03701, -0.01641]` | **`59.36%`** | `IMPROVED` |
| `c8_norm_float` | Float Locator | `1.565950` | `+0.023053 [+0.01486, +0.03075]` | `-0.024399 [-0.03319, -0.01576]` | `54.54%` | `IMPROVED` |
| `c8_lm_head_float` | Float Locator | `1.578004` | `+0.035107 [+0.02689, +0.04396]` | `-0.012345 [-0.01776, -0.00720]` | `27.60%` | `IMPROVED` |
| `c8_swiglu_float` | Float Locator | `1.598211` | `+0.055314 [+0.04762, +0.06322]` | `+0.007863 [+0.00019, +0.01521]` | `-17.58%` | `WORSE` |
| `c8_attn_p_float` | Float Locator | `1.600603` | `+0.057707 [+0.04874, +0.06677]` | `+0.010255 [+0.00225, +0.01821]` | `-22.92%` | `WORSE` |
| `hooks_equiv` | Float Floor | `1.545615` | `+0.002718 [-0.00457, +0.00991]` | `-0.044734` | `100.0%` | Floor |

**Reverse Add-One-In Direction (`Qwen2.5-7B`, `cal_eval_32`, strictly vs `hooks_equiv = 1.545615`):**

| Reverse Arm | Mean NLL | Δ vs BF16 `[95% CI]` | NLL Added vs `hooks_equiv` `[95% CI]` |
|---|---:|---:|---:|
| **`add_dots_int`** | **`1.569887`** | `+0.026991 [+0.02044, +0.03362]` | **`+0.024273 [+0.01777, +0.03086]`** |
| `add_lm_head_int` | `1.555538` | `+0.012641 [+0.00522, +0.01999]` | **`+0.009923 [+0.00463, +0.01529]`** |
| `add_norm_int` | `1.554331` | `+0.011434 [+0.00280, +0.02047]` | **`+0.008716 [+0.00235, +0.01594]`** |
| `add_swiglu_int` | `1.548772` | `+0.005875 [+0.00025, +0.01131]` | `+0.003157 [-0.00192, +0.00836]` |
| `add_attn_p_int` | `1.548202` | `+0.005305 [-0.00142, +0.01186]` | `+0.002587 [-0.00256, +0.00765]` |

---

### 2.2 `Qwen2.5-7B` — Smoothed Regime (`SmoothQuant α=0.5` on `cal_fit`, scored on ALL `64` odd docs `cal_eval_64`; `BF16 = 1.587548`)

Baseline `smooth_center8_exact = 1.600422` (`+0.012873` vs BF16); Floor `smooth_hooks_equiv = 1.594810` (`+0.007261` vs BF16); Exact `Block − hooks` gap = **`+0.005612 [-0.000602, +0.011703]`** (`UNRESOLVED`, CI crosses `0` — percentage recovery omitted as denominator is not resolved away from zero).

| Arm (`cal_eval_64`, `n=64`) | Type | Mean NLL | Δ vs BF16 `[95% CI]` | Δ vs `smooth_center8_exact` `[95% CI]` | Status |
|---|---|---:|---:|---:|---|
| `smooth_center8_exact` | Baseline | `1.600422` | `+0.012873 [+0.00678, +0.01887]` | `0.000000` | Baseline |
| **`smooth_c8_lm_head_float`** | **Float Locator (`final_norm + lm_head`)** | **`1.592380`** | **`+0.004832 [-0.00066, +0.01014]`** | **`-0.008042 [-0.01079, -0.00531]`** | **`IMPROVED`** |
| `smooth_c8_swiglu_float` | Float Locator | `1.597269` | `+0.009721 [+0.00342, +0.01586]` | `-0.003153 [-0.00781, +0.00142]` | `UNRESOLVED` |
| `smooth_c8_dots_float` | Float Locator | `1.600103` | `+0.012555 [+0.00654, +0.01847]` | `-0.000318 [-0.00564, +0.00533]` | `UNRESOLVED` |
| `smooth_c8_attn_p_float` | Float Locator | `1.601886` | `+0.014338 [+0.00825, +0.02047]` | `+0.001465 [-0.00326, +0.00653]` | `UNRESOLVED` |
| `smooth_c8_norm_wide` | Buildable Int (`0` B) | `1.607309` | `+0.019761 [+0.01440, +0.02522]` | `+0.006887 [+0.00204, +0.01200]` | `WORSE` |
| `smooth_c8_norm_float` | Float Locator | `1.609087` | `+0.021539 [+0.01628, +0.02668]` | `+0.008666 [+0.00455, +0.01282]` | `WORSE` |
| `smooth_hooks_equiv` | Float Floor | `1.594810` | `+0.007261 [+0.00149, +0.01236]` | `-0.005612 [-0.01170, +0.00060]` | Floor |

---

### 2.3 `Llama-3.1-8B` — Negative Control (`cal_eval_32`, 32 docs; `BF16 = 1.979453`, `BF16_64 = 1.997635`)

Baseline `center8_exact = 1.997407` (`+0.017955` vs BF16); Floor `hooks_equiv = 2.001228` (`+0.021776` vs BF16); Exact `Block − hooks` gap = **`-0.003821` nats** (`Block` slightly beat `hooks`).

| Arm (`cal_eval_32`) | Type | Mean NLL | Δ vs BF16 `[95% CI]` | Δ vs `center8_exact` `[95% CI]` | Status |
|---|---|---:|---:|---:|---|
| `center8_exact` | Baseline | `1.997407` | `+0.017955 [+0.00973, +0.02703]` | `0.000000` | Baseline |
| **`c8_lm_head_float`** | **Float Locator** | **`1.993503`** | **`+0.014050 [+0.00591, +0.02272]`** | **`-0.003905 [-0.00606, -0.00182]`** | **`IMPROVED`** |
| `c8_norm_float` | Float Locator | `1.996045` | `+0.016593 [+0.00936, +0.02425]` | `-0.001362 [-0.01041, +0.00772]` | `UNRESOLVED` |
| `c8_norm_wide` | Buildable Int (`0` B) | `2.003023` | `+0.023570 [+0.01701, +0.03045]` | `+0.005615 [-0.00187, +0.01308]` | `UNRESOLVED` |
| `hooks_equiv` | Float Floor | `2.001228` | `+0.021776 [+0.01449, +0.02899]` | `+0.003821` | Floor |

---

## 3. Timing & Engineering Verification

- **Micro-probe accuracy (`EXACT_BLOCK_DOTS_PROBE.json` vs live A40 run):** Probe predicted `166.0 s` per 32-doc arm (with `+30%` overhead); actual steady-state 32-doc arms measured **`152.7–163.8 s`** on Qwen and **`164.8–173.5 s`** on Llama.
- **Steady-state timing guard accuracy:** Qwen's post-`center8_exact` guard projected **`4,213.84 s`** (`70.2 min`); Llama's projected **`4,274.39 s`** (`71.2 min`); actual runner wall time was **`4,287.75 s`** (`71.5 min`, within **`1.7%`** of the batch-2+ steady projection!).
- **Zero-fallback & security invariants:** `StrictCompiledTorchDots` ran all 23 weighted exact-integer arms via compiled Triton with zero eager fallbacks; `HF_TOKEN` was deleted immediately after prefetch; account `RUNPOD_API_KEY` was never sent to the pod; `scripts/runpod_manager.py list` confirmed `0` active pods post-teardown.

---

## 4. Next Decision (Before Touching Frozen `fresh_v3`, Per `t140` Audit)

Per §5 of [EXACT_BLOCK_GAP_ABLATION_PREREGISTRATION.md](EXACT_BLOCK_GAP_ABLATION_PREREGISTRATION.md) and `t140`'s audit:
- **Do NOT spend frozen `fresh_v3` on the unchanged configuration:** `cal_eval` docs appear easier than earlier held-out splits (smoothed Qwen was `~+0.020` on `heldout_96`/`fresh_48` vs `+0.013` here, and exact Llama was `+0.0207` on `fresh_v2`), so an upper 95% CI `< +0.020` on both models is unlikely without improving `final_norm + lm_head`.
- **Recommended next step — Option A ONLY (`$0` CPU implementation & tests first, then small `cal_eval_64` GPU test):**
  - Extend offline `SmoothQuant` (`α = 0.5`, fixed, no sweep) to **`body.norm → lm_head`** (`0` extra runtime bytes, `0` extra cycles, `0` RTL changes).
  - Verify on CPU that the transform is function-preserving in BF16 and that `lm_head` is **untied** from `embed_tokens` (`tie_word_embeddings == false`) in both pinned checkpoints (`Qwen2.5-7B` and `Llama-3.1-8B`).
  - Fit on `cal_fit`, score on `cal_eval_64` for both models alongside the matching unchanged baselines on the same 64 docs; pre-register pass = resolved improvement (95% CI `< 0`) over the matching baseline on **both** models (otherwise stop and report the current result; Option B — `k=2` two-term Log8 on `lm_head` only, stating its weight-traffic cost — is a separate decision only if Option A fails).
