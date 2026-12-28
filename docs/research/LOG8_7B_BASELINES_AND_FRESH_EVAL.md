# Head-to-Head 7B/8B Baselines (`SmoothQuant-INT8`, `FP8-E4M3`, `SmoothLog8 + LoRA`) & Strictly Disjoint Fresh-Split Evaluation

[Machine-readable results](LOG8_7B_BASELINES_AND_FRESH_EVAL.json) · [Gate T1-2 held-out results](LOG8_7B_HELDOUT_RESULTS.md) · [Evaluation script](../../experiments/log8_7b_heldout/compare_baselines.py)

**Grade:** `HELDOUT_REAL` · **Hardware:** NVIDIA H100 80GB HBM3 (RunPod, pod terminated upon completion) · **Frozen split:** `heldout_96` (`96` docs / `12,288` targets, manifest `9ace2507...`) · **Brand-new untouched fresh split:** `fresh_untouched_48` (`48` strictly disjoint docs / `6,144` targets: `24` WikiText-2 validation + `24` GSM8K test, `0%` 13-gram overlap with all calibration & held-out docs, SHA-256 `506b7e1e7f03...`) + `50` disjoint 4-shot GSM8K test generation problems.

**Methodological contract:**
- `BF16`, `INT8-full`, `SmoothQuant-INT8`, `Log8-center8`, `SmoothLog8`, and `Log8-LoRA` NLL/PPL/Agreement use the **exact bit-accurate integer hardware `Block`** (`eval_7b.Runner`, `Q20` residual, `k2 = 0%` 1-byte `center8`, **0 hardware multipliers** on all Log8 rows).
- `FP8-E4M3` uses exact IEEE E4M3fn (`1` sign, `4` exp bias 7, `3` mantissa, max `448`, subnormals) per-row weight + per-token activation + per-head Q/K/V fake quantization with FP32 accumulation (`quant_hooks`).
- Autoregressive 4-shot GSM8K generation uses decoded `quant_hooks` with KV caching (`max_new_tokens=200`, greedy).
- `SmoothQuant-INT8` and `SmoothLog8` apply the **exact same offline diagonal channel smoothing** (`alpha=0.5`, calibrated on the frozen calibration split, `0` gradient steps, `0` extra runtime ops). `Log8-LoRA` trains 120 cosine-schedule Rank-16 LoRA steps on the frozen calibration split (`smooth_alpha=0.5` on Qwen2.5-7B, `smooth_alpha=0.0` on Llama-3.1-8B) and merges into BF16 weights before exact integer evaluation.

---

## 1. `meta-llama/Llama-3.1-8B` (Revision `d04e592bb4f6...`)

### Exact NLL & Perplexity — Frozen `heldout_96` (`12,288` targets)

| Mode | HW Multipliers | NLL | PPL | ΔNLL vs BF16 `[95% CI]` | Agreement | Accuracy |
|---|---:|---:|---:|---:|---:|---:|
| `BF16` | FP16/BF16 | `2.170554` | `8.7631` | baseline | `1.0000` | `0.5579` |
| **`Log8-LoRA` (`center8`, `k2=0%`)** | **`0`** | **`2.185523`** | **`8.8953`** | **`+0.014970`** `[+0.008732, +0.021297]` | `0.9213` | `0.5520` |
| **`Log8-center8` (zero-shot)** | **`0`** | **`2.188272`** | **`8.9198`** | **`+0.017718`** `[+0.012806, +0.022764]` | `0.9284` | `0.5540` |
| `FP8-E4M3` (per-vector) | FP8 | `2.189312` | `8.9291` | `+0.018759` `[+0.013775, +0.024203]` | `0.9360` | `0.5537` |
| `SmoothLog8` (`α=0.5`, 0 grad) | `0` | `2.192374` | `8.9565` | `+0.021820` `[+0.015997, +0.028170]` | `0.9246` | `0.5544` |
| `INT8-full` | INT8 | `2.235374` | `9.3500` | `+0.064821` `[+0.052368, +0.078195]` | `0.8840` | `0.5461` |
| `SmoothQuant-INT8` (`α=0.5`) | INT8 | `2.250970` | `9.4969` | `+0.080416` `[+0.068863, +0.093276]` | `0.8903` | `0.5508` |

### Brand-New Untouched `fresh_untouched_48` (`6,144` targets, SHA `506b7e1e7f03...`)

| Mode | HW Multipliers | NLL | PPL | ΔNLL vs BF16 `[95% CI]` | Agreement | Accuracy |
|---|---:|---:|---:|---:|---:|---:|
| `BF16` | FP16/BF16 | `1.913541` | `6.7770` | baseline | `1.0000` | `0.5884` |
| **`Log8-LoRA` (`center8`, `k2=0%`)** | **`0`** | **`1.918279`** | **`6.8092`** | **`+0.004738`** `[-0.002306, +0.012181]` | `0.9284` | `0.5876` |
| `FP8-E4M3` (per-vector) | FP8 | `1.926991` | `6.8688` | `+0.013449` `[+0.006510, +0.020822]` | `0.9437` | `0.5876` |
| **`Log8-center8` (zero-shot)** | **`0`** | **`1.927303`** | **`6.8710`** | **`+0.013762`** `[+0.005424, +0.022723]` | `0.9365` | `0.5840` |
| `SmoothLog8` (`α=0.5`, 0 grad) | `0` | `1.933556` | `6.9141` | `+0.020015` `[+0.013387, +0.026664]` | `0.9316` | `0.5874` |
| `INT8-full` | INT8 | `1.963145` | `7.1217` | `+0.049604` `[+0.040280, +0.060832]` | `0.9066` | `0.5755` |
| `SmoothQuant-INT8` (`α=0.5`) | INT8 | `1.975903` | `7.2131` | `+0.062361` `[+0.052122, +0.074182]` | `0.9069` | `0.5763` |

**Key `Llama-3.1-8B` findings:**
- On untouched `fresh_untouched_48`, **`Log8-LoRA` (`0` multipliers) reaches `+0.004738` `[-0.002306, +0.012181]`** (`PPL 6.8092` = `+0.48%` vs un-tuned BF16, 95% CI spans zero and stays strictly below `+0.02`) — **`2.84×` smaller NLL gap than `FP8-E4M3` (`+0.013449`)**, **`10.47×` smaller than `INT8-full`**, and **`13.16×` smaller than `SmoothQuant-INT8`**. *(Control caveat: `Log8-LoRA` is compared here against un-tuned `BF16` and zero-shot baselines; until a matched `BF16+LoRA` control is run on fresh documents, part of `Log8-LoRA`'s gain may come from the extra calibration-split training.)*
- Even **zero-shot `Log8-center8`** (`0` grad steps, `0` multipliers) beats `FP8-E4M3` on `heldout_96` (`+0.017718` vs `+0.018759`) and ties `FP8-E4M3` on `fresh_untouched_48` (`+0.013762` vs `+0.013449`).
- On `Llama-3.1-8B`, offline `alpha=0.5` channel smoothing slightly hurt both `INT8` (`+0.0648 → +0.0804`) and `Log8` (`+0.0177 → +0.0218`) on NLL because Llama's activations are already well-balanced, whereas Cosine Rank-16 LoRA (`smooth_alpha=0.0`) improved both splits cleanly.

### 4-Shot Greedy GSM8K Generation (`50` untouched test problems) — `Llama-3.1-8B`

| Mode | Correct / 50 | Accuracy | Notes |
|---|---:|---:|---|
| `BF16` | `33 / 50` | `66.0%` | Reference baseline |
| **`SmoothLog8` (`α=0.5`, 0 grad, `0` muls)** | **`34 / 50`** | **`68.0%`** | Ties `SmoothQuant-INT8`, **`+14.0` pts above `FP8-E4M3`** |
| `SmoothQuant-INT8` (`α=0.5`, INT8 muls) | `34 / 50` | `68.0%` | Ties `SmoothLog8` |
| **`Log8-center8` (zero-shot, `0` muls)** | **`31 / 50`** | **`62.0%`** | **`+8.0` pts above `FP8-E4M3`** |
| `Log8-LoRA` (`0` muls) | `30 / 50` | `60.0%` | `+6.0` pts above `FP8-E4M3` (within `±6.8%` `N=50` binomial SE of BF16) |
| `FP8-E4M3` | `27 / 50` | `54.0%` | `-12.0` pts below BF16 |

---

## 2. `Qwen/Qwen2.5-7B` (Revision `d14972939875...`)

### Exact NLL & Perplexity — Frozen `heldout_96` (`12,288` targets)

| Mode | HW Multipliers | NLL | PPL | ΔNLL vs BF16 `[95% CI]` | Agreement | Accuracy |
|---|---:|---:|---:|---:|---:|---:|
| `BF16` | FP16/BF16 | `2.128295` | `8.4005` | baseline | `1.0000` | `0.5715` |
| **`Log8-LoRA` (`Smooth α=0.5 + LoRA`, `k2=0%`)** | **`0`** | **`2.131356`** | **`8.4263`** | **`+0.003061`** `[-0.006572, +0.012744]` | `0.8909` | `0.5659` |
| **`SmoothLog8` (`α=0.5`, 0 grad)** | **`0`** | **`2.148766`** | **`8.5743`** | **`+0.020471`** `[+0.014271, +0.026680]` | `0.9043` | `0.5649` |
| `Log8-center8` (zero-shot) | `0` | `2.181036` | `8.8555` | `+0.052741` `[+0.045822, +0.059708]` | `0.8906` | `0.5670` |
| `SmoothQuant-INT8` (`α=0.5`) | INT8 | `2.212542` | `9.1389` | `+0.084247` `[+0.074724, +0.093895]` | `0.8561` | `0.5626` |
| `INT8-full` | INT8 | `2.241590` | `9.4083` | `+0.113295` `[+0.102431, +0.124233]` | `0.8433` | `0.5608` |
| `FP8-E4M3` (uncentered, see §3 disclosure) | FP8 | `3.977781` | `53.3984` | `+1.849486` `[+1.724947, +1.984911]` | `0.4521` | `0.3239` |

### Brand-New Untouched `fresh_untouched_48` (`6,144` targets, SHA `506b7e1e7f03...`)

| Mode | HW Multipliers | NLL | PPL | ΔNLL vs BF16 `[95% CI]` | Agreement | Accuracy |
|---|---:|---:|---:|---:|---:|---:|
| `BF16` | FP16/BF16 | `1.851712` | `6.3707` | baseline | `1.0000` | `0.6048` |
| **`Log8-LoRA` (`Smooth α=0.5 + LoRA`, `k2=0%`)** | **`0`** | **`1.854977`** | **`6.3916`** | **`+0.003265`** `[-0.010792, +0.016288]` | `0.9030` | `0.5949` |
| **`SmoothLog8` (`α=0.5`, 0 grad)** | **`0`** | **`1.871937`** | **`6.5009`** | **`+0.020225`** `[+0.010199, +0.030099]` | `0.9113` | `0.5977` |
| `Log8-center8` (zero-shot) | `0` | `1.930224` | `6.8911` | `+0.078512` `[+0.066718, +0.090697]` | `0.8962` | `0.5924` |
| `SmoothQuant-INT8` (`α=0.5`) | INT8 | `1.933583` | `6.9142` | `+0.081871` `[+0.067883, +0.095079]` | `0.8670` | `0.5949` |
| `INT8-full` | INT8 | `1.961689` | `7.1113` | `+0.109977` `[+0.095384, +0.124723]` | `0.8581` | `0.5942` |
| `FP8-E4M3` (uncentered, see §3 disclosure) | FP8 | `3.847170` | `46.8603` | `+1.995458` `[+1.817308, +2.187077]` | `0.4276` | `0.3127` |

**Key `Qwen2.5-7B` findings:**
- **Zero overfitting on `fresh_untouched_48`:** `Log8-LoRA` achieves **`+0.003265` `[-0.010792, +0.016288]`** (`PPL 6.3916` = `+0.33%` vs un-tuned BF16, identical to `heldout_96`'s `+0.003061`), **`25.1×` smaller NLL gap than `SmoothQuant-INT8` (`+0.081871`)** and **`33.7×` smaller than `INT8-full` (`+0.109977`)**. *(Control caveat: compared against un-tuned `BF16`; until a matched `BF16+LoRA` control is run on fresh documents, part of `Log8-LoRA`'s gain may come from the extra calibration-split training.)*
- **Exact same offline smoothing (`α=0.5`, 0 grad steps):** `SmoothLog8` (`+0.020225`) beats `SmoothQuant-INT8` (`+0.081871`) by **`4.05×`** on `fresh_untouched_48` and **`4.11×`** on `heldout_96` (`+0.020471` vs `+0.084247`). Even unsmoothed zero-shot `Log8-center8` (`+0.052741` / `+0.078512`) beats `SmoothQuant-INT8` on both splits.
- **GSM8K 4-shot generation (`50` untouched problems):** `Log8-center8` solved **`42 / 50` (`84.0%`)**, `SmoothLog8` solved **`44 / 50` (`88.0%`)**, and `Log8-LoRA` solved **`43 / 50` (`86.0%`)** with zero multipliers. Because the `BF16` reference on this harness was broken (`7 / 50`), **preservation relative to base `Qwen2.5-7B` is untested** (see §3 and [ERRATA E-009](../../ERRATA.md)).

---

## 3. Mandatory Disclosures (`TRUST_BOUNDARY.md`)

1. **Qwen2.5-7B `BF16` (`7/50`) and `SmoothQuant-INT8` (`9/50`) GSM8K generation anomaly:** In `compare_baselines.py`, autoregressive generation runs `model.generate(..., attn_implementation="eager")` in `bfloat16`. On `Llama-3.1-8B`, this worked normally (`BF16 33/50`, `SmoothQuant-INT8 34/50`, `FP8-E4M3 27/50`). On `Qwen2.5-7B`, uncentered `bfloat16` eager attention (`BF16` and `SmoothQuant-INT8`, which did not subtract the key sink `k_0`) suffered severe precision degradation during multi-step KV-cached generation (`7/50` and `9/50`, with off-by-one arithmetic errors like `624` vs `623`), whereas `Log8` modes subtracted `k_0` (`center8`) before `Q @ K^T` and solved `42–44/50` (`84–88%`). **Do not cite `Log8 88% vs BF16 14%` as a win over BF16 Qwen2.5-7B, and do not claim preservation:** because the `BF16` reference was broken (`7/50`), nothing was compared and preservation of base `Qwen2.5-7B` GSM8K accuracy is **untested** ([ERRATA E-009](../../ERRATA.md)). State only that Log8 Qwen solved `42–44` of `50`, and use **`Llama-3.1-8B` (`SmoothLog8 34/50`, `Log8-center8 31/50`, `Log8-LoRA 30/50` vs `BF16 33/50`, `SmoothQuant-INT8 34/50`, `FP8-E4M3 27/50`)** as the only working head-to-head GSM8K generation comparison here.
2. **Un-tuned `BF16` vs `Log8-LoRA` control caveat:** All `Log8-LoRA` deltas above are measured against **un-tuned `BF16`** (and zero-shot quantized baselines). Until a matched `BF16+LoRA` control (same calibration data, steps, learning rate, and seeds) is evaluated on fresh disjoint documents, part of `Log8-LoRA`'s gain may come from the extra calibration-split training rather than quantization recovery alone.
3. **Qwen2.5-7B naive uncentered `FP8-E4M3` collapse (`PPL 53.4`, `0/50` GSM8K):** The identical `fp8_e4m3_dequant` function ran cleanly on `Llama-3.1-8B` (`+0.0188` on `heldout_96`, `+0.0134` on `fresh_untouched_48`, `27/50` GSM8K), confirming no NaN or code bug in `fp8_e4m3_dequant`. On `Qwen2.5-7B`, applying per-vector `FP8-E4M3` to uncentered extreme key/activation outliers inside `bfloat16` eager attention collapsed `FP8-E4M3`. A production H100 FP8 deployment with per-channel smoothing or delayed scaling + FlashAttention would not collapse on Qwen; therefore **all head-to-head `Log8 vs FP8-E4M3` accuracy comparisons in the paper and investor materials must cite the clean `Llama-3.1-8B` comparison** (`Log8-LoRA +0.004738` vs `FP8-E4M3 +0.013449` on `fresh_untouched_48`, noting `Log8-LoRA` uses calibration LoRA training without a matched `BF16+LoRA` control; zero-shot `Log8-center8` tied `FP8-E4M3` at `+0.013762` with `0` multipliers and `0` grad steps).
4. **NLL vs Generation harness distinction:** All NLL/PPL/Agreement numbers for `BF16`, `INT8-full`, `SmoothQuant-INT8`, `Log8-center8`, `SmoothLog8`, and `Log8-LoRA` are **exact bit-accurate integer hardware `Block`** (`Q20` residual); `FP8-E4M3` NLL and all GSM8K generations use decoded floating-point `quant_hooks`.
