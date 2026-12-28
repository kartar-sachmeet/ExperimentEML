# Pre-Registered 7B/8B GPU Gap Resolution: Qwen GSM8K Root Cause, 300-Problem Paired Eval, Matched `BF16+LoRA` Control on `fresh_v2`, BOS-Safe `center8`, and Cal-NLL Alpha

**Date:** 25 December 2026 · **Grade:** `HELDOUT_REAL` · **Hardware:** NVIDIA H100 80GB HBM3 (`8/8` bit-exact CUDA vs C++ Q14/Q18 selftest passed before both models ran; `12,449.6s` total)
**Pre-Registration:** [GPU_GAPS_PREREGISTRATION.md](GPU_GAPS_PREREGISTRATION.md) · **Frozen Splits:** [manifest_v2.json](../../experiments/log8_7b_heldout/corpus/manifest_v2.json) · **Machine-Readable Data:** [LOG8_7B_GAPS_RESOLUTION.json](LOG8_7B_GAPS_RESOLUTION.json) (per-model backups: [LOG8_7B_GAPS_QWEN.json](LOG8_7B_GAPS_QWEN.json), [LOG8_7B_GAPS_LLAMA.json](LOG8_7B_GAPS_LLAMA.json))

---

## Executive Verdict (All Pre-Registered Items)

| Item | Pre-Registered Question | Outcome | Headline Evidence |
|---|---|---|---|
| **Item 3a** | Root cause of earlier `Qwen2.5-7B` `7/50` BF16 GSM8K failure | **CONFIRMED** | `eager_bf16` reproduces `5/25 (20.0%)`; toggling **any one** of `eager_fp32_attn`, `sdpa_bf16`, or `eager_bf16_centered` (`k - k[0]`, no Log8) restores **`24/25 (96.0%)`**. |
| **Item 3b** | `Qwen2.5-7B` `300`-problem paired GSM8K on working FP32-attention harness (4-shot, float `working_quant_hooks`) | **PASS (`Log8-center8` & `SmoothLog8`)** | Working `BF16`: **`250/300 (83.33%)`** (`BF16_sdpa`: `247/300 = 82.33%`). **Untrained `Log8-center8` (0 grad steps, Log8 format hooks): `251/300 (83.67%)`** (`+0.33 pp [-2.67, +3.33]`, McNemar `p = 1.0000`). `SmoothQuant-INT8`: `247/300 (82.33%)`. `SmoothLog8`: `244/300 (81.33%)`. `Log8-LoRA (KL)`: `241/300 (80.33%)`. Uncentered `FP8-E4M3`: `0/300` even with FP32 attention. |
| **Item 4** | Matched 2-seed `BF16+LoRA` vs `Log8-LoRA` on unseen `fresh_v2` (96 docs, 0% 13-gram overlap) | **PASS (with honest Llama-CE caveat)** | **`Qwen2.5-7B`:** matched `Log8-LoRA (CE) − BF16+LoRA (CE) = +0.009597 [+0.00346, +0.01569]` (95% CI hi `< +0.02`); `Log8-LoRA (KL) ΔBF16 = +0.018698` (`drift = -0.00317`, `pure quant = +0.02187`). **`Llama-3.1-8B`:** `Log8-LoRA (KL) ΔBF16 = +0.010080 [+0.00482, +0.01618]` (`drift = -0.00731`, `pure quant = +0.01739`); `BF16+LoRA (CE)` overfit `+0.1243` on `fresh_v2` while `Log8-LoRA (CE)` resisted overfitting (`-0.1060` vs `BF16+LoRA (CE)`, pure quant `+0.0273`). |
| **Bonus 1** | Strictly causal BOS-safe `center8` (`k1`, `mu_cal`) vs `center8` on `fresh_v2` | **NULL / NO WIN** | Neither `center8_k1` nor `center8_mucal` beats `center8` with 95% CI `< 0` on either model (`Qwen`: `-0.00065` / `-0.00202`; `Llama`: `+0.00025` / `-0.00171`, all CIs span zero). Keep standard `center8`. |
| **Bonus 2** | End-to-end cal-NLL global `alpha` selector (`quant_hooks` surrogate) | **FAIL (both models)** | Pre-registered gate required `Qwen α* > 0` AND `Llama α* = 0`; float `quant_hooks` failed both (`Qwen α* = 0.0`, `Llama α* = 0.5`, `-0.00222 [-0.00760, +0.00306]`, CI spans zero). |

---

## 1. Item 3a · `Qwen2.5-7B` GSM8K `7/50` Root-Cause Isolation (`gsm8k_diag_25.jsonl`)

Tested on the first 25 problems of the exact earlier 50-problem split (`506b7e1e...`, pinned in `gsm8k_diag_25.jsonl`, SHA-256 `29fcd0fa...`), greedy 4-shot, `batch_size=1`, `max_new_tokens=200`, changing **one factor at a time**:

| Condition | Single Factor Changed vs `eager_bf16` | Correct / 25 | Accuracy | Verdict |
|---|---|---:|---:|---|
| `eager_bf16` | *(Exact `compare_baselines.py` BF16 baseline)* | **`5 / 25`** | **`20.0%`** | Reproduces `7/50` collapse (`<= 30%`) |
| `eager_fp32_attn` | Upcast `Q, K, V, mask` to FP32 inside `eager_attention_forward` | **`24 / 25`** | **`96.0%`** | **CONFIRMED** (`>= 70%`) |
| `sdpa_bf16` | Switch `attn_implementation` from `"eager"` to `"sdpa"` | **`24 / 25`** | **`96.0%`** | **CONFIRMED** (`>= 70%`) |
| `eager_bf16_centered` | Subtract `k[0]` (`key - key[:, :, :1, :]`) in BF16 eager, **no Log8** | **`24 / 25`** | **`96.0%`** | **CONFIRMED** (`>= 70%`) |

**Root cause isolated (attention precision / uncentered-key sensitivity):** The 1-factor toggles confirm that the `7/50` (`5/25` reproduced here) collapse is specific to uncentered `bfloat16` eager attention on `Qwen2.5-7B` (producing broken arithmetic strings such as `"4 * 125 -  = 499"`). Switching to FP32 attention (`eager_fp32_attn`), native PyTorch `sdpa_bf16`, **or** causal key centering (`k - k[0]`) independently restores accuracy from `5/25 (20.0%)` to `24/25 (96.0%)`. *(Note: the toggles isolate attention-path sensitivity rather than logging internal intermediate overflow vs cancellation magnitudes directly.)* This retires the broken-reference caveat in [ERRATA E-009](../../ERRATA.md).

---

## 2. Item 3b · `Qwen2.5-7B` `300`-Problem Paired GSM8K Evaluation (`gsm8k_300_v2.jsonl`)

Evaluated on `300` brand-new disjoint GSM8K test problems (`gsm8k_300_v2.jsonl`, SHA-256 `7a38c540...`, verified `0` 13-word-gram overlap with `calibration_v1`, `heldout_v1`, `fresh_untouched_48`, old 50 GSM8K, and `fresh_v2`), using the working FP32-attention harness (`fp32_attn=True`) with exact per-row left-padded `first_tok_idx` centering.

**Mandatory 16-problem batch parity gate (`batch=1` vs `batch=16`):** **PASSED**
- `bf16`: `batch1 = 13/16`, `batch16 = 12/16` (`ok_exact_matches = 15/16`, `pred_exact_matches = 15/16`, `token_exact_rate = 0.6097`).
- `log8_center8`: `batch1 = 13/16`, `batch16 = 13/16` (`ok_exact_matches = 16/16`, `pred_exact_matches = 15/16`, `token_exact_rate = 0.4678`).
*(Note: `token_exact_rate` compares the full `max_new_tokens=200` `gen_ids` slice including post-EOS padding and any batched decoding trajectory divergence; final extracted answer correctness parity was `15/16` for `bf16` and `16/16` for `log8_center8`.)*

| Format (`Qwen2.5-7B`, 4-Shot, Float `working_quant_hooks` + FP32 Attn) | Format Family | Correct / 300 | Accuracy | Paired Δ vs `BF16` `[95% CI]` | McNemar `p` (`W/L`) | Paired Δ vs `BF16+LoRA_CE` `[95% CI]` | Pre-Reg Gate (`≥ -2.0 pp`, `CI lo ≥ -5.0 pp`) |
|---|---|---:|---:|---:|---:|---:|---|
| **`Log8-center8` (untrained, 0 grad steps)** | Log8 (hook) | **`251 / 300`** | **`83.67%`** | **`+0.33 pp [-2.67, +3.33]`** | `1.0000` (`12/11`) | `+13.67 pp [+9.00, +18.33]` | **PASS** |
| `BF16` (`eager_fp32_attn`, reference) | BF16 | `250 / 300` | `83.33%` | `0.00 pp` (ref) | `1.0000` (`0/0`) | `+13.33 pp [+8.33, +18.33]` | Reference |
| `BF16_sdpa` (native PyTorch SDPA) | BF16 | `247 / 300` | `82.33%` | `-1.00 pp [-3.00, +1.00]` | `0.5078` (`3/6`) | `+12.33 pp [+7.33, +17.33]` | Cross-check |
| `SmoothQuant-INT8` (`α=0.5`, 0 grad) | INT8 (hook) | `247 / 300` | `82.33%` | `-1.00 pp [-4.33, +2.67]` | `0.7111` (`13/16`) | `+12.33 pp [+7.67, +17.00]` | **PASS** |
| `SmoothLog8` (`α=0.5`, 0 grad) | Log8 (hook) | `244 / 300` | `81.33%` | `-2.00 pp [-4.67, +0.67]` | `0.2379` (`6/12`) | `+11.33 pp [+6.33, +16.33]` | **PASS** (boundary) |
| `Log8-LoRA_KL` (`seed 0`) | Log8 (hook) | `241 / 300` | `80.33%` | `-3.00 pp [-6.33, +0.33]` | `0.1078` (`8/17`) | `+10.33 pp [+5.67, +15.00]` | Misses `-2.0 pp` gate (`p=0.11`) |
| `Log8-LoRA_CE` (`seed 0`) | Log8 (hook) | `218 / 300` | `72.67%` | `-10.67 pp [-15.33, -6.00]` | `0.0000` (`11/43`) | `+2.67 pp [-1.00, +6.33]` | CE forgetting (`p=0.23` vs `BF16+LoRA`) |
| `BF16+LoRA_CE` (`seed 0`) | BF16 | `210 / 300` | `70.00%` | `-13.33 pp [-18.33, -8.33]` | `0.0000` (`10/50`) | `0.00 pp` (ctrl) | CE forgetting control |
| `FP8-E4M3` (uncentered per-vector keys) | FP8 (hook) | `0 / 300` | `0.00%` | `-83.33 pp [-87.33, -79.00]` | `0.0000` (`0/250`) | `-70.00 pp [-75.00, -64.67]` | **FAIL** (uncentered FP8 hook) |

**Key GSM8K-300 takeaways:**
1. **Untrained 1-byte `Log8-center8` (`0` training steps, 4-shot prompt, floating-point `working_quant_hooks`) preserves `Qwen2.5-7B`'s GSM8K reasoning accuracy (`251/300 = 83.67%` vs working `BF16` `250/300 = 83.33%`, `+0.33 pp [-2.67, +3.33]`, `p = 1.0000`)**, clearing the pre-registered preservation gate cleanly. *(Scope note: GSM8K generation uses floating-point dequantized format hooks with KV caching rather than the exact integer hardware `Block` or measured multiplierless silicon execution.)*
2. **CE fine-tuning on `calibration_v1` hurts multi-step GSM8K generation (`-13.33 pp` on `BF16+LoRA_CE`, `-10.67 pp` on `Log8-LoRA_CE`)**, whereas pure-KL QAT (`Log8-LoRA_KL`) largely avoids that forgetting (`241/300 = 80.33%`, `-3.00 pp`, `p = 0.1078`).
3. **Fair `FP8-E4M3` caveat:** Under our uncentered per-vector `FP8-E4M3` hook, `Qwen2.5-7B` still scored `0/300` even with FP32 attention. Adding causal key centering (`k - k[0]`) to FP8 was not tested here, so both the exact failure mechanism and whether centered FP8 recovers remain unverified.

---

## 3. Item 4 · Matched 2-Seed `BF16+LoRA` vs `Log8-LoRA` Control on Unseen `fresh_v2.jsonl`

Evaluated via **exact bit-accurate integer `eval_7b.Runner`** on brand-new unseen `fresh_v2.jsonl` (`96` docs = `48` wiki + `24` math + `24` code, `12,288` target tokens, SHA-256 `6bc1cad9...`, verified `0` 13-word-gram overlap with every earlier split). Every LoRA arm ran `steps=120`, `lr=5e-5`, `rank=16`, `lora_alpha=32`, `batch=4`, `grad_accum=4`, `cosine=True`, `seeds=[0, 1]` on `calibration_v1.jsonl`, with **matched `smooth_alpha`** (`0.5` on both Qwen CE arms, `0.0` on both Llama CE arms) and verified non-zero Frobenius weight updates (`||ΔW|| > 0` for all 12 runs).

### 3.1 `Qwen/Qwen2.5-7B` (`fresh_v2`, 2-seed mean paired contrast, `20,000`-draw stratified bootstrap)

| Contrast on `fresh_v2` (96 docs, 12,288 targets) | Pooled ΔNLL `[95% CI]` | Wiki (48) | Math (24) | Code (24) | Seed 0 ΔNLL | Seed 1 ΔNLL |
|---|---:|---:|---:|---:|---:|---:|
| `BF16+LoRA (CE) − BF16` (`||ΔW|| = 9.59 / 9.52`) | `-0.134758 [-0.1587, -0.1111]` | `-0.1922` | `+0.0151` | `-0.1698` | `-0.13519` | `-0.13432` |
| `Log8-LoRA (CE) − BF16` (`||ΔW|| = 9.32 / 9.26`) | `-0.125161 [-0.1494, -0.1011]` | `-0.1805` | `+0.0052` | `-0.1450` | `-0.12361` | `-0.12671` |
| **`Log8-LoRA (CE) − BF16+LoRA (CE)` (matched control)** | **`+0.009597 [+0.00346, +0.01569]`** | **`+0.0117`** | **`-0.0099`** | **`+0.0249`** | **`+0.01158`** | **`+0.00761`** |
| `Log8-LoRA (CE)` pure quant (`Log8(W') − BF16(W')`) | `+0.014826 [+0.00956, +0.02018]` | `+0.0187` | `-0.0014` | `+0.0234` | `+0.01658` | `+0.01308` |
| **`Log8-LoRA (KL) − BF16`** (`||ΔW|| = 2.44 / 2.48`) | **`+0.018698 [+0.01369, +0.02387]`** | **`+0.0193`** | **`+0.0016`** | **`+0.0345`** | **`+0.01940`** | **`+0.01799`** |
| ↳ `BF16(W'_KL) − BF16` *(calibration drift)* | `-0.003173 [-0.00391, -0.00249]` | `-0.0027` | `-0.0081` | `+0.0009` | `-0.00327` | `-0.00308` |
| ↳ `Log8(W'_KL) − BF16(W'_KL)` *(pure quant gap)* | `+0.021871 [+0.01685, +0.02706]` | `+0.0221` | `+0.0097` | `+0.0336` | `+0.02267` | `+0.02107` |

### 3.2 `meta-llama/Llama-3.1-8B` (`fresh_v2`, 2-seed mean paired contrast, `20,000`-draw stratified bootstrap)

| Contrast on `fresh_v2` (96 docs, 12,288 targets) | Pooled ΔNLL `[95% CI]` | Wiki (48) | Math (24) | Code (24) | Seed 0 ΔNLL | Seed 1 ΔNLL |
|---|---:|---:|---:|---:|---:|---:|
| `BF16+LoRA (CE) − BF16` (`||ΔW|| = 8.23 / 8.20`) | `+0.124313 [+0.0686, +0.1810]` | `+0.1917` | `+0.0711` | `+0.0427` | `+0.13271` | `+0.11591` |
| `Log8-LoRA (CE) − BF16` (`||ΔW|| = 7.96 / 7.91`) | `+0.018354 [-0.0301, +0.0675]` | `+0.1064` | `-0.1496` | `+0.0102` | `+0.02606` | `+0.01065` |
| `Log8-LoRA (CE) − BF16+LoRA (CE)` *(see caveat!)* | `-0.105959 [-0.1290, -0.0852]` | `-0.0853` | `-0.2207` | `-0.0325` | `-0.10666` | `-0.10526` |
| `Log8-LoRA (CE)` pure quant (`Log8(W') − BF16(W')`) | `+0.027265 [+0.01356, +0.04189]` | `+0.0466` | `-0.0008` | `+0.0167` | `+0.03146` | `+0.02307` |
| **`Log8-LoRA (KL) − BF16`** (`||ΔW|| = 2.26 / 2.44`) | **`+0.010080 [+0.00482, +0.01618]`** | **`+0.0212`** | **`-0.0143`** | **`+0.0122`** | **`+0.01158`** | **`+0.00858`** |
| ↳ `BF16(W'_KL) − BF16` *(calibration drift)* | `-0.007307 [-0.00964, -0.00494]` | `-0.0032` | `-0.0179` | `-0.0050` | `-0.00738` | `-0.00723` |
| ↳ `Log8(W'_KL) − BF16(W'_KL)` *(pure quant gap)* | `+0.017387 [+0.01293, +0.02236]` | `+0.0244` | `+0.0036` | `+0.0172` | `+0.01896` | `+0.01581` |

**Honest scientific interpretation of Item 4:**
1. **`Qwen2.5-7B` passes the matched `BF16+LoRA` control decisively:** Even when `BF16+LoRA (CE)` receives identical calibration training (`-0.1348` nats vs base BF16), matched 1-byte `Log8-LoRA (CE)` stays at **`+0.009597 [+0.00346, +0.01569]`** (both individual seeds' 95% CI upper bounds `< +0.02`).
2. **Pure-KL QAT (`Log8-LoRA (KL)`) has small calibration drift on unseen `fresh_v2` (`-0.00317` on Qwen, `-0.00731` on Llama):** On `fresh_v2`, `Log8-LoRA (KL)` reaches **`+0.010080 [+0.00482, +0.01618]`** on `Llama-3.1-8B` (pure quant `+0.01739`) and **`+0.018698 [+0.01369, +0.02387]`** on `Qwen2.5-7B` (pure quant `+0.02187`). *(Note: these `fresh_v2` results measure drift for this run only and do not retroactively decompose Run 2's earlier `+0.0031` overall / `-0.0472` total Math Δ vs BF16 on `heldout_96`.)*
3. **Plain caveat on `Llama-3.1-8B` CE:** At `lr=5e-5` on `128` calibration docs, `BF16+LoRA (CE)` overfit and degraded `fresh_v2` by `+0.1243` nats, whereas `Log8-LoRA (CE)` did not exhibit the same degradation (`-0.1060` vs `BF16+LoRA (CE)`; mechanism not isolated). Do **not** cite `-0.106` as "Log8 beats BF16"; the honest Llama quantization gap is **`+0.01739`** (pure quant of `Log8-LoRA (KL)`) / **`+0.02727`** (pure quant of `Log8-LoRA (CE)`).

---

## 4. Bonus 1 & Bonus 2 · Honest Null / Negative Results on `fresh_v2`

### 4.1 Strictly Causal BOS-Safe `center8` (`center8_k1`, `center8_mucal`) — **NULL**

| Model | `center8` vs `BF16` | `center8_k1` vs `BF16` | `center8_mucal` vs `BF16` | `center8_k1 − center8` `[95% CI]` | `center8_mucal − center8` `[95% CI]` | Gate (`CI hi < 0`) |
|---|---:|---:|---:|---:|---:|---|
| `Qwen2.5-7B` | `+0.064106` | `+0.063456` | `+0.062085` | `-0.000651 [-0.00488, +0.00347]` | `-0.002022 [-0.00619, +0.00207]` | **NULL** |
| `Llama-3.1-8B` | `+0.020675` | `+0.020929` | `+0.018965` | `+0.000254 [-0.00347, +0.00401]` | `-0.001710 [-0.00631, +0.00281]` | **NULL** |

Neither BOS-safe variant clears `95% CI hi < 0` on either model (`mu_cal` shows a small `-0.0017` to `-0.0020` point dip, statistically indistinguishable from zero). Standard `center8` (`k - k[0]`) remains the right default.

### 4.2 End-to-End Calibration-NLL Global `alpha` Selector (`quant_hooks` Surrogate) — **FAIL (Both Models)**

| Model | Cal-NLL (`0.0 / 0.25 / 0.5 / 0.75`) | Selected `α*` | `fresh_v2` Δ vs `BF16` | `fresh_v2` Δ vs `center8` `[95% CI]` | Pre-Reg Gate (`Qwen α*>0`, `Llama α*=0`) |
|---|---|---:|---:|---:|---|
| `Qwen2.5-7B` | `1.4173 / 1.4177 / 1.4180 / 1.4197` | `0.0` | `+0.064106` | `0.000000 [0.00000, 0.00000]` | **FAIL** (required `α* > 0`; `α=0.5` untested on `fresh_v2`) |
| `Llama-3.1-8B` | `1.7529 / 1.7505 / 1.7503 / 1.7528` | `0.5` | `+0.018459` | `-0.002216 [-0.00760, +0.00306]` | **FAIL** (required `α* = 0`; CI vs `center8` spans zero) |

Both halves of the pre-registered selector gate failed (`Qwen` picked `0.0`, `Llama` picked `0.5`). The float `quant_hooks` surrogate omits exact integer norm/SwiGLU/residual scaling; any future automatic `alpha` selector must score directly on the exact integer `eval_7b.Runner` over calibration docs rather than a float hook surrogate.
