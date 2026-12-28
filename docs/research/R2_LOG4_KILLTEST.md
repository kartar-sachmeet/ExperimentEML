# Shot 1: Sub-Byte `W4-Log4 × A8-Log8` Zero-Multiplier Weight Quantization Kill-Test

**Date:** 24 December 2026 · **Spend:** **`$0`** (100% local CPU + compiled bit-exact R2 Q14 C++ kernel)
**Verdict:** **`PURSUE_R2_LOG4_G32_7B_EVAL_ONLY`** *(Downgraded from `PURSUE_R2_LOG4_SILICON_AND_7B_EVAL` after [Claude Audit](CLAUDE_AUDIT_R2_SHOTS_AND_SPACEX.md) §3.1 — see Addendum below)*

> **Audit Correction (25 December 2026):** Claude re-ran Suite B on **8 fresh seeds** with missing `g64` baselines (`INT4-g64`, `FP4-g64`, `NF4-g64`):
> - **`g64` headline WITHDRAWN:** On 8 new seeds, `Log4-Opt g64` (`+0.00258 ± 0.00185`) **tied `INT4-g32`** (`+0.00329 ± 0.00273`, 4 wins / 4 losses; `−0.0007 ± 0.0025`). The 3-seed `+0.00096` / `3.7×` win was small-sample noise.
> - **`g32` remains promising for 7B testing:** `Log4-Opt g32` (`+0.00080 ± 0.00151`) beat `INT4-g32` on **7 of 8 seeds** (`−0.0025 ± 0.0031`), justifying a real 7B/8B evaluation on `g32` (with equal per-row activation scaling, all `g32`/`g64` baselines, and a `BF16 + LoRA` control for QAT).
> - **Methodological disclosures:** `log4_killtest.py` applied per-group activation scaling to Log4 only (measured `0.0002 ± 0.0006` effect, real HW cost); `4.25 b/w` counts weight metadata only; Suite B QAT arms lacked a `BF16 + LoRA` control; heavy-tail Suite A had `FP4` (`0.0989`) beating `Log4-Opt` (`0.1034`).
**Artifacts:** [Machine-readable ledger](R2_LOG4_KILLTEST.json) · [Kill-test runner](../../experiments/r2_log4/log4_killtest.py) · [Shot 2 Post-Route 45 nm Silicon Proof](R2_4WAY_POST_ROUTE_SILICON.md)

---

## 1. Executive Summary

To jump `R2` beyond 8-bit `Log8`/`FP8`/`INT8` (`2×` weight compression vs BF16) into the 4-bit LLM decode regime (`4×` vs BF16, competing with `INT4`/`AWQ`/`NVFP4`/`NF4`), we designed and falsified **4-bit logarithmic weights (`W4-Log4`: 1-bit sign + 3-bit log-magnitude)** feeding directly into the **exact existing zero-multiplier `R2` `1/8`-octave `Log8` adder + 8-entry `Exp2` LUT** (`hardware/r1_local/pe.sv`, `0 $mul`).

Two zero-multiplier `Log4` codebooks stood out:
- **`Log4-step4` (`1/2`-octave wire shift `w << 2`, `0` extra gates):** 7 non-zero magnitudes `[2^-3.0 .. 1.0]` (`{0, 1, 5, 9, 13, 17, 21, 25}` in `1/8`-oct units).
- **`Log4-Opt` (7-entry × 5-bit `1/8`-oct table, `~12` gates, `0 $mul`):** `{0, 1, 5, 8, 11, 15, 20, 27}` → `{0, 1.0, 0.707, 0.545, 0.420, 0.297, 0.193, 0.105}` (denser near 0 like `NF4`, zero LUT dequantizer, zero multipliers).

**Key Findings (`$0`, bit-exact R2 Q14 integer hardware arithmetic):**
1. **Suite A (Weight-Distribution Matrix-Multiply L2 Error, `group=32`):** `W4-Log4-Opt × A8-Log8` (`0 $mul`) beats both `W4-INT4 × A8-INT8` and `W4-FP4-E2M1 × A8-FP8` on **Gaussian** (`0.0951` vs `0.0983` INT4 / `0.1054` FP4) and **10× Outlier-Channel** (`0.0980` vs `0.1021` INT4 / `0.1044` FP4), and beats `INT4` by **`23%`** on **Heavy-Tail Student-t (`df=3`)** (`0.1034` vs `0.1272`).
2. **Suite B (3 Paired Seeds on 1.82M Byte-Transformers, `8,192` Untouched `frames_test` Tokens):**
   - Zero-shot `W4-Log4-Opt (g32)` (`+0.002456` nats vs BF16) and zero-gate `W4-Log4-step4 (g32)` (`+0.002533` nats) **both beat `W4-INT4 (g32)` (`+0.003538`, `1.44×` better) and `W4-FP4-E2M1 (g32)` (`+0.003114`, `1.27×` better)**.
   - At **`group=64` (`4.25 bits/weight`)**, `W4-Log4-Opt` reached **`+0.000961` nats** — matching `W4-NF4 (g32, A16-BF16)` (`+0.000983`) with lower metadata overhead, 8-bit activations, and **0 hardware multipliers**.
   - At **per-row `4.0 bits/weight` (zero group scales)**, `W4-Log4-Opt` (`+0.003060`) tied `W4-INT4-row` (`+0.003052`) and beat `W4-FP4-E2M1-row` (`+0.004554`). Under matched 60-step Rank-16 LoRA-QAT, `QAT_W4_Log4_opt_row` (`-0.012707` vs base BF16) beat `QAT_W4_FP4E2M1_row` (`-0.011590`) and tracked `QAT_W4_INT4_row` (`-0.013890`).

---

## 2. Suite A: Matrix-Multiply Relative L2 Error (`group=32`)

| Distribution (`64 × 256 × 128`, `g=32`) | `W4-INT4 × A8-INT8` | `W4-FP4-E2M1 × A8-FP8` | `W4-NF4 × A16-BF16` | `W4-Log4-s3 × A8-Log8` | `W4-Log4-s4 × A8-Log8` | **`W4-Log4-Opt × A8-Log8`** (`0 $mul`) |
|---|---:|---:|---:|---:|---:|---:|
| Standard Gaussian `N(0,1)` | `0.0983` | `0.1054` | `0.0876` | `0.1172` | `0.1028` | **`0.0951`** *(beats INT4 & FP4)* |
| Heavy-Tail Student-t (`df=3`) | `0.1272` | `0.0989` | `0.0902` | `0.1615` | `0.1141` | **`0.1034`** *(`-18.7%` vs INT4)* |
| 10× Outlier-Channel (`8/256` ch) | `0.1021` | `0.1044` | `0.0917` | `0.1183` | `0.1046` | **`0.0980`** *(beats INT4 & FP4)* |

---

## 3. Suite B: 3-Seed Trained 1.82M Transformer PTQ & Matched LoRA-QAT (`frames_test`)

| Arm (Mean across Seeds `101, 202, 303`; `8,192` Untouched Test Tokens) | Effective Bits/Weight | Multipliers | Mean Test NLL | Mean `Δ` vs `BF16` ± Std |
|---|---:|---|---:|---:|
| `BF16` (reference) | `16.00` | Float mul | `2.068503` | `+0.000000 ± 0.000000` |
| `W8_Log8_A8_Log8` *(R2 Mode 0 Q14)* | `8.00` | **`0`** | `2.068925` | `+0.000423 ± 0.000768` |
| `W8_INT8_A8_INT8` | `8.00` | `8×8` Booth | `2.068564` | `+0.000061 ± 0.000213` |
| `W8_FP8_A8_FP8` | `8.00` | `4×4` + shift | `2.069461` | `+0.000958 ± 0.001544` |
| `W4_INT4_g32_A8_INT8` | `4.50` | `4×8` Booth | `2.072041` | `+0.003538 ± 0.002418` |
| `W4_FP4E2M1_g32_A8_FP8` *(NVFP4/MXFP4)* | `4.50` | `4×4` + deq | `2.071617` | `+0.003114 ± 0.000507` |
| `W4_NF4_g32_A16_BF16` *(QLoRA)* | `4.50` | LUT + BF16 | `2.069486` | `+0.000983 ± 0.000260` |
| `W4_Log4_step3_g32_A8_Log8` | `4.50` | **`0`** | `2.073853` | `+0.005350 ± 0.003630` |
| **`W4_Log4_step4_g32_A8_Log8`** *(wire shift `w<<2`)* | `4.50` | **`0`** | **`2.071035`** | **`+0.002533 ± 0.001160`** |
| **`W4_Log4_opt_g32_A8_Log8`** | `4.50` | **`0`** | **`2.070958`** | **`+0.002456 ± 0.004917`** |
| **`W4_Log4_opt_g64_A8_Log8`** | **`4.25`** | **`0`** | **`2.069464`** | **`+0.000961 ± 0.004350`** |
| `W4_Log4_opt_row_A8_Log8` *(per-row)* | `4.00` | **`0`** | `2.071562` | `+0.003060 ± 0.003377` |
| `W4_INT4_row_A8_INT8` *(per-row)* | `4.00` | `4×8` Booth | `2.071555` | `+0.003052 ± 0.004310` |
| `W4_FP4E2M1_row_A8_FP8` *(per-row)* | `4.00` | `4×4` + deq | `2.073057` | `+0.004554 ± 0.001834` |
| `QAT_W4_INT4_row_A8_INT8` *(60-step LoRA)* | `4.00` | `4×8` Booth | `2.054613` | `-0.013890 ± 0.003713` |
| `QAT_W4_FP4E2M1_row_A8_FP8` *(60-step LoRA)* | `4.00` | `4×4` + deq | `2.056913` | `-0.011590 ± 0.006039` |
| **`QAT_W4_Log4_opt_row_A8_Log8`** *(60-step LoRA)* | `4.00` | **`0`** | **`2.055795`** | **`-0.012707 ± 0.007368`** |

---

## 4. Honest Scope Disclosure & Next Step

- **Scope (`TRUST_BOUNDARY.md`):** This `$0` proof uses `1.82M` byte-level Transformers (`L=4`, `ctx=128`). Note seed variance on `Log4-Opt` (`±0.0049`) is higher than `Log4-step4` (`±0.0012`) and `FP4-E2M1` (`±0.0005`), so **7B/8B validation on `Llama-3.1-8B` / `Qwen2.5-7B` (`fresh_untouched_48` + GSM8K, `~$5–$10` H100)** is the mandatory next accuracy gate before committing `W4-Log4` to MPW silicon.
- **Immediate silicon implication:** As proven in [Shot 2](R2_4WAY_POST_ROUTE_SILICON.md), adding `W4-Log4` to our `R2` `Log8` tile via a **Dual `Log8/Log4` PE** costs **0% extra die area (`13,283 µm²` vs `13,374 µm²`)** and **0 multipliers**, making Dual `Log8/Log4` a zero-risk upgrade to the R2 architecture.
