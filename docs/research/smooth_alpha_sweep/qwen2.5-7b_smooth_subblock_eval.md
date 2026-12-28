# Log8 held-out evaluation · Qwen/Qwen2.5-7B

Grade `HELDOUT_REAL` · revision `d149729398750b98c0af14eb82c78cfe92750796` · corpus manifest `9ace2507cc915574a13e09c942e0a23206ad69ceaa62b2a398406dbfb83b0c0d` · 96 documents, 12288 targets · backend `torch` · 20000 paired draws, seed 20261219.

| Mode | NLL | PPL | Agreement | Correct | Δ vs BF16 [95% CI] |
|---|---:|---:|---:|---:|---:|
| BF16 | 2.128295 | 8.4005 | 12288 | 7023 | 0 |
| qat-center8 | 2.174730 | 8.7998 | 10973 | 6965 | +0.046435 [+0.039577, +0.053198] |

| Mode | wiki Δ [95% CI] | code Δ [95% CI] | math Δ [95% CI] |
|---|---:|---:|---:|
| qat-center8 | +0.046878 [+0.036920, +0.056677] | +0.038602 [+0.024567, +0.053339] | +0.053382 [+0.041633, +0.065355] |

## Gate configs for this model (Holm within model, m = 6)

The pre-registered decision uses `gate.py` over both primary models (m = 12).

| Config | Run | Δ NLL | p | Holm upper | Pass |
|---|---|---:|---:|---:|---|
| center8-k2 | no | — | 1.00000 | — | — |
| center8-k2@10 | no | — | 1.00000 | — | — |
| selective-k2:0.125 | no | — | 1.00000 | — | — |
| selective-k2:0.25 | no | — | 1.00000 | — | — |
| selective-k2:0.5 | no | — | 1.00000 | — | — |
| qat-center8 | yes | +0.046453 | 1.00000 | +0.054870 | — |

## Modeled R2 energy (DeepSeek-1.5B R2 workload, fraction transferred)

**B=1, HBM2, 45nm SRAM.** INT8 65.6284, BF16-input 122.7610 mJ/token. Log8 beats both at every k2 fraction (the INT8 line would cross at 2.615369, BF16 at 80.659349).

| k2 fraction | mJ/token | vs INT8 | vs BF16 | beats both |
|---:|---:|---:|---:|---|
| 0.000 | 63.7138 | -2.92% | -48.10% | yes |
| 0.125 | 63.8053 | -2.78% | -48.02% | yes |
| 0.250 | 63.8968 | -2.64% | -47.95% | yes |
| 0.500 | 64.0798 | -2.36% | -47.80% | yes |
| 1.000 | 64.4459 | -1.80% | -47.50% | yes |

**B=4, HBM2, 45nm SRAM.** INT8 17.9175, BF16-input 33.1306 mJ/token. Log8 beats INT8 while the k2 fraction is below **0.791344** and BF16 below 21.572613, so it beats both below 0.791344 (at most 44 of 56 R2 pairs).

| k2 fraction | mJ/token | vs INT8 | vs BF16 | beats both |
|---:|---:|---:|---:|---|
| 0.000 | 17.3382 | -3.23% | -47.67% | yes |
| 0.125 | 17.4297 | -2.72% | -47.39% | yes |
| 0.250 | 17.5212 | -2.21% | -47.11% | yes |
| 0.500 | 17.7042 | -1.19% | -46.56% | yes |
| 1.000 | 18.0703 | +0.85% | -45.46% | no |

## Registers

| Mode | Minimum | Maximum | Signed bits |
|---|---:|---:|---:|
| qat-center8 | -10198010308 | 3088867190 | 35 |

Wall time 343.9 s, peak host RSS 9.57 GiB.
