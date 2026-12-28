# Log8 held-out evaluation · meta-llama/Llama-3.1-8B

Grade `HELDOUT_REAL` · revision `d04e592bb4f6aa9cfee91e2e20afa771667e1d4b` · corpus manifest `9ace2507cc915574a13e09c942e0a23206ad69ceaa62b2a398406dbfb83b0c0d` · 96 documents, 12288 targets · backend `torch` · 20000 paired draws, seed 20261219.

| Mode | NLL | PPL | Agreement | Correct | Δ vs BF16 [95% CI] |
|---|---:|---:|---:|---:|---:|
| BF16 | 2.170554 | 8.7631 | 12288 | 6855 | 0 |
| qat-center8 | 2.190705 | 8.9415 | 11382 | 6816 | +0.020151 [+0.014639, +0.026067] |

| Mode | wiki Δ [95% CI] | code Δ [95% CI] | math Δ [95% CI] |
|---|---:|---:|---:|
| qat-center8 | +0.028685 [+0.019015, +0.039369] | +0.015567 [+0.008232, +0.023529] | +0.007666 [+0.000845, +0.014611] |

## Gate configs for this model (Holm within model, m = 6)

The pre-registered decision uses `gate.py` over both primary models (m = 12).

| Config | Run | Δ NLL | p | Holm upper | Pass |
|---|---|---:|---:|---:|---|
| center8-k2 | no | — | 1.00000 | — | — |
| center8-k2@10 | no | — | 1.00000 | — | — |
| selective-k2:0.125 | no | — | 1.00000 | — | — |
| selective-k2:0.25 | no | — | 1.00000 | — | — |
| selective-k2:0.5 | no | — | 1.00000 | — | — |
| qat-center8 | yes | +0.020158 | 0.51247 | +0.028262 | — |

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
| qat-center8 | -288443325 | 314973877 | 30 |

Wall time 340.7 s, peak host RSS 8.90 GiB.
