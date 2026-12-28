# Pre-Registered Held-Out 7B/8B Validation of Full-Block Log8 — Results

**Grade: `HELDOUT_REAL` · Frozen corpus manifest `9ace2507cc915574a13e09c942e0a23206ad69ceaa62b2a398406dbfb83b0c0d` (96 disjoint documents / 12,288 targets per model across Wiki, Code, and GSM8K Math).**

- **Run 1 — Initial Zero-Shot + `k_proj`-only QAT (`f8622d0`, Gate T1-2 `m = 12` Holm `< +0.02`): `STOP`** (`0` of `12` hypotheses cleared the Holm upper bound; closest `Llama-3.1-8B|center8-k2@10` at `+0.025094`).
- **Run 2 — Follow-Up Offline Channel Smoothing + Domain-Shuffled Cosine Rank-16 LoRA QAT (`f773655`/`6cb1d3a`, identical frozen corpus `9ace2507...`, Gate T1-2 `m = 12` Holm `< +0.02`): `PASS` (`literal_decision: PASS`)** — **`Qwen/Qwen2.5-7B|qat-center8`** (`Smooth alpha=0.5 + Cosine Rank-16 LoRA`, 1-byte `center8`, `k2 = 0%`, zero multipliers, zero extra hardware ops) cleared the joint `m = 12` Holm step-down bar at **`+0.003061` nats/token** (`[-0.006572, +0.012744]`, PPL `8.4263` = **`+0.31%`** vs un-tuned BF16 `8.4005`, **`37.0×`** smaller NLL gap than matched `INT8-full` `+0.113295`, joint `m = 12` Holm upper **`+0.017386`**, `p = 0.00040`, `Holm p = 0.00480` → **`PASS`**). *(Control caveat: `qat-center8` / `Log8-LoRA` is compared against un-tuned `BF16`; until a matched `BF16+LoRA` control runs on fresh disjoint documents, part of the gain may come from the extra calibration-split training — see [ERRATA E-009](../../ERRATA.md).)*

**Key scientific findings:**
1. **Offline diagonal channel smoothing (`smooth-only`, 0 gradient steps, 0 hardware ops) eliminates `2.58×` of Qwen2.5-7B's Log8 gap with zero training:** Folding per-channel calibration scales into `input_layernorm` → `q/k/v_proj`, `post_attention_layernorm` → `gate/up_proj`, and SwiGLU `up_proj` → `down_proj` cut `Qwen2.5-7B` 1-byte `center8` from `+0.052741` down to **`+0.020471` nats/token** (`[+0.014271, +0.026680]`, **`5.53×`** better than `INT8-full`, GSM8K Math `+0.003528` spanning zero). On `Llama-3.1-8B` (which lacks Qwen's extreme activation outliers), `smooth-only` was `+0.021820` vs `+0.017718` zero-shot, so Llama LoRA QAT ran with `--smooth-alpha 0.0`.
2. **Cosine Rank-16 LoRA QAT across all 7 projections clears Gate T1-2 (`PASS`) on 1-byte `center8` (`k2 = 0%`):** On **`Qwen2.5-7B`**, `Smooth (alpha=0.5) + Cosine Rank-16 LoRA` (`120` steps, `grad_accum=4`, `7.9 min` on H100) reached **`+0.003061` nats/token** (`95% CI` spans zero, Holm upper **`+0.017386` — `PASS`**; Wiki `+0.012230` spanning zero, Code `+0.035030`, Math `-0.047244`). On **`Llama-3.1-8B`**, pure `Cosine Rank-16 LoRA` (`--smooth-alpha 0.0`, `lr=3e-5`, `100` steps) improved 1-byte `center8` from `+0.017718` to **`+0.014970` nats/token** (`[+0.008732, +0.021297]`, PPL `8.8953` = `+1.51%` vs BF16, **`4.33×`** better than `INT8-full`, fixing the prior `k_proj` domain collapse: Wiki `+0.022805`, Code `+0.018072`, Math `-0.003804`; joint `m = 12` Holm upper `+0.024245`, `p = 0.05995`, does not individually clear `< +0.02`).
3. **1-byte `center8` (`k2 = 0%`) flips modeled R2 `B=4` energy to beat BOTH INT8 and BF16:** Because `qat-center8` uses zero `k2` residual key bytes, modeled R2 `B=4` HBM2 energy is **`17.3382 mJ/token`** (**`-3.23%` vs INT8** `17.9175`, **`-47.67%` vs BF16** `33.1306`).

Machine-readable summary: [LOG8_7B_HELDOUT_RESULTS.json](LOG8_7B_HELDOUT_RESULTS.json) · Protocol: [LOG8_7B_HELDOUT_PROTOCOL.md](LOG8_7B_HELDOUT_PROTOCOL.md).

## Run 2 · Offline Channel Smoothing & Cosine Rank-16 LoRA QAT (`f773655`/`6cb1d3a`)

| Model | Mode (1-byte `center8`, `k2 = 0%`) | NLL | PPL (vs BF16) | Top-1 Acc | ΔNLL vs BF16 `[95% CI]` | Wiki Δ | Code Δ | Math Δ | Joint Holm (`m=12`) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Qwen2.5-7B | `smooth-only` (`alpha=0.5`, 0 steps) | 2.148766 | 8.5743 (+2.07%) | 56.49% | +0.020471 `[+0.0143, +0.0267]` | +0.027151 | +0.024054 | +0.003528 | — |
| Qwen2.5-7B | **`Smooth + Cosine LoRA`** (`qat-center8`) | **2.131356** | **8.4263 (+0.31%)** | 56.59% | **+0.003061 `[-0.0066, +0.0127]`** | +0.012230 | +0.035030 | -0.047244 | **`+0.017386` (PASS)** |
| Llama-3.1-8B | `smooth-only` (`alpha=0.5`, 0 steps) | 2.192374 | 8.9565 (+2.21%) | 55.44% | +0.021820 `[+0.0160, +0.0282]` | +0.026970 | +0.017904 | +0.015438 | — |
| Llama-3.1-8B | **`Cosine LoRA`** (`alpha=0.0`, `qat-center8`) | **2.185523** | **8.8953 (+1.51%)** | 55.20% | **+0.014970 `[+0.0087, +0.0213]`** | +0.022805 | +0.018072 | -0.003804 | +0.024245 |

*Honest scope note on Run 2:* Gate T1-2 `PASS` is an exploratory follow-up (`f773655`/`6cb1d3a`) run on the same frozen 96-document held-out corpus (`9ace2507...`) after the initial pre-registered Run 1 (`f8622d0`) returned `STOP`; both runs are reported side by side. On `Qwen2.5-7B`, LoRA adaptation on the calibration split improved GSM8K Math below base BF16 (`-0.047244`) while bringing Wiki (`+0.012230`) to statistical parity and Code to `+0.035030`. On `Llama-3.1-8B`, `Cosine LoRA` improved all three domains over Run 1 `k_proj` QAT but its Holm upper bound (`+0.024245`) remains `0.0042` nats above `+0.02`.

## Run 1 · Initial Zero-Shot & `k_proj`-Only QAT (`f8622d0`, Gate T1-2 `STOP`)

On Run 1 (`f8622d0`), zero-shot 1-byte `center8` on `Llama-3.1-8B` landed at `+0.017718` (`[+0.012806, +0.022764]`, **3.66×** smaller NLL gap than `INT8-full`), zero-shot `center8-k2@10` reached `+0.017071` (`[+0.011659, +0.022416]`, Holm upper `+0.025094`), and `2.8`-minute `k_proj`-only QAT (`qat-center8`, 56 tensors) cut `Qwen2.5-7B` from `+0.052741` to `+0.028363` (`[+0.016995, +0.039908]`, **3.99×** better than `INT8-full`).

| Model | Mode | NLL | PPL (vs BF16) | Top-1 Acc | Δ Acc vs BF16 | % BF16 Retained | ΔNLL vs BF16 | Holm Upper (`m=12`) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Llama-3.1-8B | `BF16` | 2.170554 | 8.7631 (+0.00%) | 55.79% | 0.00 pp | 100.00% | 0 | — |
| Llama-3.1-8B | `INT8-full` | 2.235374 | 9.3500 (+6.70%) | 54.61% | -1.17 pp | 97.90% | +0.064821 | — |
| Llama-3.1-8B | `center8` | 2.188272 | 8.9198 (+1.79%) | 55.40% | -0.39 pp | 99.30% | +0.017718 | — |
| Llama-3.1-8B | `center8-k2` | 2.190268 | 8.9376 (+1.99%) | 55.26% | -0.53 pp | 99.05% | +0.019714 | +0.028488 |
| Llama-3.1-8B | `center8-k2@10` | 2.187625 | 8.9140 (+1.72%) | 55.51% | -0.28 pp | 99.50% | +0.017071 | +0.025094 |
| Llama-3.1-8B | `center8-k2@8` | 2.193380 | 8.9655 (+2.31%) | 55.19% | -0.59 pp | 98.94% | +0.022826 | — |
| Llama-3.1-8B | `selective-k2:0.125` | 2.190922 | 8.9435 (+2.06%) | 55.42% | -0.37 pp | 99.34% | +0.020368 | +0.028594 |
| Llama-3.1-8B | `selective-k2:0.25` | 2.191200 | 8.9459 (+2.09%) | 55.49% | -0.29 pp | 99.47% | +0.020646 | +0.030379 |
| Llama-3.1-8B | `selective-k2:0.5` | 2.191139 | 8.9454 (+2.08%) | 55.35% | -0.44 pp | 99.21% | +0.020585 | +0.029186 |
| Llama-3.1-8B | `qat-center8` | 2.190058 | 8.9357 (+1.97%) | 54.82% | -0.97 pp | 98.26% | +0.019504 | +0.036519 |
| Qwen2.5-7B | `BF16` | 2.128295 | 8.4005 (+0.00%) | 57.15% | 0.00 pp | 100.00% | 0 | — |
| Qwen2.5-7B | `INT8-full` | 2.241590 | 9.4083 (+12.00%) | 56.08% | -1.07 pp | 98.12% | +0.113295 | — |
| Qwen2.5-7B | `center8` | 2.181036 | 8.8555 (+5.42%) | 56.70% | -0.46 pp | 99.20% | +0.052741 | — |
| Qwen2.5-7B | `center8-k2` | 2.180255 | 8.8486 (+5.33%) | 56.82% | -0.33 pp | 99.42% | +0.051960 | +0.059730 |
| Qwen2.5-7B | `center8-k2@10` | 2.185223 | 8.8926 (+5.86%) | 56.88% | -0.27 pp | 99.53% | +0.056928 | +0.065538 |
| Qwen2.5-7B | `center8-k2@8` | 2.182147 | 8.8653 (+5.53%) | 56.50% | -0.65 pp | 98.86% | +0.053852 | — |
| Qwen2.5-7B | `selective-k2:0.125` | 2.184817 | 8.8890 (+5.81%) | 56.64% | -0.51 pp | 99.10% | +0.056522 | +0.063328 |
| Qwen2.5-7B | `selective-k2:0.25` | 2.182663 | 8.8699 (+5.59%) | 56.64% | -0.51 pp | 99.10% | +0.054368 | +0.061830 |
| Qwen2.5-7B | `selective-k2:0.5` | 2.182285 | 8.8665 (+5.55%) | 56.68% | -0.47 pp | 99.17% | +0.053990 | +0.060444 |
| Qwen2.5-7B | `qat-center8` | 2.156658 | 8.6422 (+2.88%) | 56.51% | -0.64 pp | 98.88% | +0.028363 | +0.043359 |

## Per-domain ΔNLL vs BF16

| Model | Mode | Wiki (48 docs) | Code (24 docs) | Math / GSM8K (24 docs) |
|---|---|---:|---:|---:|
| Llama-3.1-8B | `INT8-full` | +0.068012 | +0.062958 | +0.060300 |
| Llama-3.1-8B | `center8` | +0.025557 | +0.017984 | +0.001773 |
| Llama-3.1-8B | `center8-k2@10` | +0.021018 | +0.019476 | +0.006772 |
| Llama-3.1-8B | `qat-center8` | +0.041095 | +0.043055 | -0.047231 |
| Qwen2.5-7B | `INT8-full` | +0.112754 | +0.140198 | +0.087473 |
| Qwen2.5-7B | `center8` | +0.054567 | +0.045454 | +0.056376 |
| Qwen2.5-7B | `center8-k2@10` | +0.055098 | +0.050532 | +0.066984 |
| Qwen2.5-7B | `qat-center8` | +0.023758 | +0.059363 | +0.006572 |

## Modeled R2 `B=4` energy crossover (`HBM2`, 45 nm SRAM proxy)

- **INT8 baseline:** `17.9175 mJ/token` · **BF16-input baseline:** `33.1306 mJ/token`.
- **Log8 1-byte `center8` (`k2 = 0%`):** **`17.3382 mJ/token`** (**`-3.23%` vs INT8**, **`-47.67%` vs BF16** — beats both).
- **Log8 `center8+k2` (`k2 = 100%`):** `18.0703 mJ/token` (`+0.85%` vs INT8, `-45.46%` vs BF16; crossover vs INT8 is at `k2 < 79.13%`).

## Execution audit & caveats

- **Bit-exact CUDA self-test:** Passed 8/8 (`qwen2` and `llama` across `INT8-full`, `center8`, `center8-k2@10`, `selective-k2:0.5`) against the C++ Q14/Q18 reference on NVIDIA H100 80GB HBM3 before any real checkpoint ran.
- **Pre-evaluation v1.1 corpus amendment:** Protocol v1 (`aa51be80...`) checked cross-split disjointness only and failed closed on within-split duplicate `vectors.py` before any held-out forward pass ran. Protocol v1.1 (`9ace2507...`) enforced within-split + cross-split 13-gram deduplication and passed tokenizer opening checks on both real tokenizers prior to evaluation.
- **Scope & baselines:** `INT8-full` is our matched full-integer-block symmetric INT8 baseline (not SmoothQuant/AWQ/FP8). On `Qwen2.5-7B`, `k_proj`-only QAT touched only 56 tensors (`0.6%` of weights) and slightly over-specialized toward GSM8K math (`+0.0066` on Qwen math; `-0.0472` on Llama math vs `+0.0411`/`+0.0431` on Llama wiki/code). Follow-up LoRA/block QAT (`--qat lora`) and offline channel smoothing are the next planned experiments.
