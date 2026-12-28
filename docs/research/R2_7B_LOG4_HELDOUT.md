# Pre-Registered 7B/8B `W4-Log4-g32` Held-Out Evaluation (Fixed Codebooks + Matched `BF16+LoRA` Control)

**Date:** 25 December 2026 · **Grade:** `HELDOUT_REAL` · **Hardware:** NVIDIA H100 80GB HBM3 (`773.3s` total)
**Corpus:** Frozen disjoint v1.1 manifest `9ace2507cc915574a13e09c942e0a23206ad69ceaa62b2a398406dbfb83b0c0d` (`128` calibration docs, `96` held-out docs / `12,288` targets per model; pinned HF revisions `d04e592b` and `d1497293` with explicit BOS parity).
**Harness:** [eval_7b_log4.py](../../experiments/r2_log4/eval_7b_log4.py) · **Regression Tests:** [test_r2_log4_codebooks.py](../../tests/test_r2_log4_codebooks.py) (`17/17` pass, `0.00e+00` diff vs brute-force argmin) · **Machine-Readable Data:** [R2_7B_LOG4_HELDOUT.json](R2_7B_LOG4_HELDOUT.json)

> [!NOTE]
> **Bug-fix provenance:** An earlier H100 run of `eval_7b_log4.py` produced invalid `Log4` perplexity (`644,535` on Llama / `22,502` on Qwen) due to descending codebook order (`[0.0, 1.0, 0.707, ...]`) passed to `torch.bucketize` and a zero-gradient pure-KL `QAT_BF16_control`. That invalid output was quarantined to `/tmp/R2_7B_LOG4_HELDOUT_INVALID_SORTBUG.json`. This run uses strictly ascending sorted codebooks (`sorted(...)` + fail-closed ascending guard, locked by `test_r2_log4_codebooks.py`) and matched `0.5*KL + 0.5*CE` across **every** QAT arm (including `QAT_BF16_control`, verified `||ΔW|| = 11.35` on Llama and `11.17` on Qwen).

---

## Pre-Registered Gate Verdict: **`PASS_LOG4_G32_FOR_7B`**

- **Rule:** On **BOTH** `meta-llama/Llama-3.1-8B` and `Qwen/Qwen2.5-7B`, with **strict equal per-token (per-row) activation scaling** across all formats:
  1. Zero-shot PTQ `W4-Log4-Opt-g32 + A8-Log8` (`0` multipliers) beats `W4-INT4-g32 + A8-INT8` with paired 95% CI upper bound `< 0`: **`ptq_pass_all = true`** (`Llama`: `-0.042769 [-0.05439, -0.03145]`, wins `77/96`; `Qwen`: `-0.029106 [-0.04236, -0.01612]`, wins `65/96`).
  2. Matched QAT `W4-Log4-Opt-g32 + A8-Log8` beats `QAT W4-INT4-g32 + A8-INT8` relative to `QAT_BF16_control`: **`qat_pass_all = true`** (`Llama`: `-0.012502 [-0.02130, -0.00388]`, wins `62/96`; `Qwen`: `-0.025441 [-0.03606, -0.01516]`, wins `68/96`).

---

## 1. Zero-Shot PTQ Summary (`96` Held-Out Docs, Strict Equal Per-Row Activation Scaling)

| Format | HW Muls | `Llama-3.1-8B` NLL (PPL) | `Llama` Δ vs BF16 `[95% CI]` | `Qwen2.5-7B` NLL (PPL) | `Qwen` Δ vs BF16 `[95% CI]` |
|---|---:|---:|---:|---:|---:|
| `BF16` (reference) | BF16 | `2.170485` (`8.7625`) | `0.000000` | `2.129331` (`8.4092`) | `0.000000` |
| `W8-Log8 + A8-Log8` (8-bit ref) | `0` | `2.181522` (`8.8598`) | `+0.011037 [+0.0077, +0.0143]` | `2.136305` (`8.4681`) | `+0.006974 [+0.0041, +0.0099]` |
| `W4-NF4-g32 + A16-BF16` *(16b act!)* | BF16 | `2.243109` (`9.4226`) | `+0.072624 [+0.0572, +0.0891]` | `2.162989` (`8.6971`) | `+0.033658 [+0.0259, +0.0411]` |
| **`W4-Log4-Opt-g32 + A8-Log8`** | **`0`** | **`2.247339` (`9.4625`)** | **`+0.076854 [+0.0589, +0.0966]`** | **`2.167891` (`8.7398`)** | **`+0.038560 [+0.0294, +0.0472]`** |
| **`W4-Log4-Opt-g64 + A8-Log8`** | **`0`** | **`2.254674` (`9.5322`)** | **`+0.084189 [+0.0656, +0.1044]`** | **`2.155048` (`8.6283`)** | **`+0.025717 [+0.0159, +0.0354]`** |
| `W4-Log4-step4-g32 + A8-Log8` | `0` | `2.263351` (`9.6153`) | `+0.092866 [+0.0723, +0.1159]` | `2.160947` (`8.6794`) | `+0.031616 [+0.0228, +0.0406]` |
| `W4-FP4-E2M1-g32 + A8-FP8` | FP8 | `2.261802` (`9.6004`) | `+0.091317 [+0.0730, +0.1125]` | `2.164714` (`8.7121`) | `+0.035383 [+0.0252, +0.0455]` |
| `W4-FP4-E2M1-g64 + A8-FP8` | FP8 | `2.268691` (`9.6667`) | `+0.098206 [+0.0809, +0.1177]` | `2.168229` (`8.7428`) | `+0.038898 [+0.0283, +0.0493]` |
| `W4-INT4-g32 + A8-INT8` | INT8 | `2.290108` (`9.8760`) | `+0.119623 [+0.0990, +0.1426]` | `2.196997` (`8.9980`) | `+0.067666 [+0.0560, +0.0795]` |
| `W4-INT4-g64 + A8-INT8` | INT8 | `2.319351` (`10.1691`) | `+0.148866 [+0.1264, +0.1742]` | `2.209005` (`9.1067`) | `+0.079674 [+0.0663, +0.0934]` |

### Paired Zero-Shot Head-to-Head Contrasts

| Contrast (`cand − ref`, negative = Log4 wins) | `Llama-3.1-8B` ΔNLL `[95% CI]` (Wins) | `Qwen2.5-7B` ΔNLL `[95% CI]` (Wins) |
|---|---:|---:|
| **`Log4-Opt-g32 − INT4-g32`** | **`-0.042769 [-0.05439, -0.03145]` (`77/96`)** | **`-0.029106 [-0.04236, -0.01612]` (`65/96`)** |
| **`Log4-Opt-g32 − FP4-E2M1-g32`** | **`-0.014463 [-0.02474, -0.00448]` (`58/96`)** | `+0.003177 [-0.01039, +0.01649]` (`45/96`, CI spans 0) |
| `Log4-Opt-g32 − NF4-g32 (A16-BF16)` | `+0.004230 [-0.00343, +0.01232]` (`42/96`, CI spans 0) | `+0.004902 [-0.00355, +0.01359]` (`46/96`, CI spans 0) |
| `Log4-Opt-g64 − INT4-g64` | `-0.064677 [-0.07798, -0.05157]` (`85/96`) | `-0.053957 [-0.06676, -0.04189]` (`76/96`) |
| `Log4-Opt-g64 − INT4-g32` | `-0.035434 [-0.04706, -0.02377]` (`69/96`) | `-0.041949 [-0.05321, -0.03100]` (`77/96`) |

---

## 2. Offline Smooth (`α = 0.5`, 0 Grad Steps, Domain-Shuffled 32 Cal Docs)

| Format | `Llama-3.1-8B` Δ vs BF16 `[95% CI]` | `Qwen2.5-7B` Δ vs BF16 `[95% CI]` |
|---|---:|---:|
| **`Smooth W4-Log4-Opt-g32 + A8-Log8`** | **`+0.064964 [+0.0489, +0.0834]`** | **`+0.026788 [+0.0174, +0.0358]`** |
| `Smooth W4-FP4-E2M1-g32 + A8-FP8` | `+0.070798 [+0.0559, +0.0880]` | `+0.031870 [+0.0221, +0.0418]` |
| `Smooth W4-INT4-g32 + A8-INT8` | `+0.129208 [+0.1077, +0.1533]` | `+0.075353 [+0.0627, +0.0894]` |

---

## 3. Matched LoRA QAT (`120` Steps `0.5*KL + 0.5*CE`) WITH Trained `QAT_BF16_control`

| Arm (`120` steps, `rank=16`, `lr=1.5e-4`) | `Llama` Δ vs Base BF16 | **`Llama` Δ vs `QAT_BF16_control`** (`||ΔW||`) | `Qwen` Δ vs Base BF16 | **`Qwen` Δ vs `QAT_BF16_control`** (`||ΔW||`) |
|---|---:|---:|---:|---:|
| `QAT_BF16_control` | `-0.250132` | `0.000000` (`11.35`) | `-0.187305` | `0.000000` (`11.17`) |
| **`QAT W4-Log4-Opt-g32 + A8-Log8`** | `-0.185324` | **`+0.064809 [+0.0466, +0.0850]`** (`11.25`) | `-0.155345` | **`+0.031959 [+0.0240, +0.0399]`** (`11.18`) |
| `QAT W4-FP4-E2M1-g32 + A8-FP8` | `-0.182874` | `+0.067259 [+0.0469, +0.0905]` (`11.28`) | `-0.151607` | `+0.035697 [+0.0284, +0.0434]` (`11.22`) |
| `QAT W4-INT4-g32 + A8-INT8` | `-0.172821` | `+0.077311 [+0.0583, +0.0980]` (`11.22`) | `-0.129905` | `+0.057400 [+0.0474, +0.0682]` (`11.46`) |

- **Matched QAT Head-to-Head:**
  - `QAT Log4-Opt-g32 − QAT INT4-g32`: **`-0.012502 [-0.02130, -0.00388]`** (`62/96` wins) on `Llama-3.1-8B` and **`-0.025441 [-0.03606, -0.01516]`** (`68/96` wins) on `Qwen2.5-7B` — both 95% CIs strictly `< 0`.
  - `QAT Log4-Opt-g32 − QAT FP4-g32`: `-0.002450 [-0.01252, +0.00737]` (`Llama`) and `-0.003738 [-0.01390, +0.00643]` (`Qwen`) — 95% CIs span zero (no statistically significant difference detected; does not establish equivalence).

## Scope & Caveats
1. `eval_7b_log4.py` hooks the 7 decoder linear projections (`q/k/v/o/gate/up/down_proj`) with floating-point fake-quantized linear math (matching Claude's §3.1 equal-activation-scaling protocol), **not** the exact integer Q20 `eval_7b.Runner` attention/norm/SwiGLU block or measured multiplierless hardware execution.
2. Comparing QAT arms to un-tuned base BF16 would misrepresent `-0.185` / `-0.155` as "beating BF16"; the `QAT_BF16_control` (`-0.250` / `-0.187`) shows the remaining gap vs trained `BF16+LoRA` is `+0.0648` (`Llama`) and `+0.0320` (`Qwen`). Because each QAT arm is trained independently (`||ΔW|| ≈ 11.2–11.5`), QAT head-to-head deltas reflect combined quantization and LoRA adaptation differences rather than pure quantization noise alone.
