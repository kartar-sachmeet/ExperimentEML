# Full-block Log8 on 64 documents

**Keep R2 residual precision configurable.** Centering after RoPE and encoding a second K byte together gave the lowest Q20 NLL among the three fixes on every checkpoint. Only DeepSeek came under the strict +0.02 nats/token BF16 budget by point estimate. No tested configuration of the corrected full block had a 95% upper endpoint below that budget. The paired loss increase for the combined fix was larger on Python than on WikiText for all three checkpoints.

- DeepSeek k2 moved from −0.00728 on the [four openings](R1_FULL_BLOCK_LOG8.md) to +0.021277. Centering alone missed at +0.033999. The combined +0.019492 is close enough to the boundary that the data leave the decision open. Centering's incremental gain over k2 is uncertain.
- SmolLM2 exceeded the budget even with projections alone (+0.052541). The combined fix reached +0.076487. Neither the key changes nor the fractional sweep recovered that gap.
- Pythia benefited most from combining the changes. Centering improved k2 by 0.059158 nats/token. The remaining +0.030920 exceeds the budget across its interval. Test the earlier two-byte guard design on independent openings before committing to a wider weight store.

## R2 precision decision

For a **replay prototype**, use the following [block arithmetic](R1_FULL_BLOCK_LOG8.md#arithmetic-contract) with center8-k2. These sizes describe measured storage requirements. No common silicon minimum meets the quality criterion in this sweep.

- Store one Log8 byte per weight, Q and V component, and two per K component, plus row scales. Retain the first post-RoPE Q20 key per sequence and KV head. Subtract it before encoding K, reconstruct the primary byte, then encode the remainder with its own peak. Sum two separately drained QK dots. Keep PV and projections single-pass. Standalone center8 drops the correction byte and dot, retaining the fixed reference key. Standalone k2 omits subtraction. INT8-full uses the original matched integer block without either intervention.
- Keep signed int32 Q14 PE sums, Q18 logs and Q20 linear drains with the reference int64 arithmetic. For b fractional bits, store the signed two's-complement code floor((x + 2^(19−b)) / 2^(20−b)) for a Q20 integer x when b < 20. Store x directly at b = 20. Sign-extend and shift left by 20−b on read. Apply on embedding and every residual write, including the single combined write per NeoX layer. Keep addition wide before rounding.
- **Q8 is the narrowest tested DeepSeek point pass**, requiring 21 signed bits including the 8 fractional bits. Its interval reaches +0.021009. Q10 and Q20 also passed by point, Q12 through Q16 missed. The data show no monotone threshold. SmolLM2 and Pythia had their smallest observed penalties at Q10, requiring 25 and 21 signed bits respectively. Both missed. A common 25-bit register with 10 fractional bits can replay all three Q10 traces. For these combined-mode traces the shared minimum signed widths at Q8/10/12/14/16/20 are 23/25/27/29/31/35 bits. Use 35 bits to retain Q20 across these observations.
- Extrema cover rounded writes across every layer and batch. The least signed width for [lo, hi] is one plus the bit length of max(−lo−1, hi, 0). Narrowing to this width preserves those stored codes exactly. The runner measures wide intermediates and does not simulate saturation. Bound intermediate overflow and test longer, independent sequences before freezing RTL. No block timing, area or power was measured.

## Reading the tables

Each checkpoint scores 48 WikiText and 16 Python openings (6,144 and 2,048 targets). Each resets at BOS and scores 128 next tokens. The [projection study](R1_Q14_MULTI_MODEL.md) supplies the pinned corpus and checkpoint identities. All 64 token hashes were checked per model. BF16 means BF16 parameters with FP32 computation. Four-document batches reproduced every published projection-only Log8 loss exactly. BF16 correct counts matched per document. Maximum absolute differences in summed BF16 document loss versus the earlier eight-document batches were 0.000105, 0.000084 and 0.004888 nats respectively (rounded). All differences below use the new paired references.

NLL and Δ use nats per target. PPL is exp(pooled NLL). Agreement and correct count matches to BF16 and ground truth out of 8,192. Unsuffixed full blocks use Q20. @b selects b fractional bits for residuals only. The sweep reuses the lowest pooled NLL fix at Q20 per model. Register extrema are integer codes. Linked JSON includes scores per opening and intervals for all metrics.

NumPy seed 20261219 drives 10,000 paired draws of whole documents with replacement within each domain, preserving the 48/16 split. Each domain table uses a separate within-domain bootstrap with the same seed. Intervals are pointwise 2.5th and 97.5th percentiles. These openings include the exploratory four. Selection and evaluation use the same corpus, with no multiplicity correction. Compare within a tokenizer.

## [DeepSeek](R1_FULL_BLOCK_LOG8_64DOC_FULL.json)

| Mode | NLL | PPL | Agreement | Correct | Δ vs BF16 [95% CI] |
|---|---:|---:|---:|---:|---:|
| BF16 | 4.568220 | 96.3724 | 8192 | 2556 | 0 |
| Log8-Q14 | 4.568994 | 96.4470 | 7435 | 2576 | +0.000773 [-0.006948, +0.008366] |
| center8 | 4.602220 | 99.7054 | 7164 | 2515 | +0.033999 [+0.023065, +0.045010] |
| k2 | 4.589497 | 98.4449 | 7212 | 2537 | +0.021277 [+0.011348, +0.031143] |
| center8-k2 | 4.587712 | 98.2693 | 7235 | 2556 | +0.019492 [+0.009066, +0.029474] |
| INT8-full | 4.705670 | 110.5723 | 6234 | 2443 | +0.137449 [+0.115313, +0.160092] |
| center8-k2@8 | 4.579471 | 97.4629 | 7231 | 2561 | +0.011251 [+0.001069, +0.021009] |
| center8-k2@10 | 4.584208 | 97.9256 | 7221 | 2542 | +0.015987 [+0.006304, +0.025728] |
| center8-k2@12 | 4.588717 | 98.3682 | 7256 | 2536 | +0.020497 [+0.010590, +0.030340] |
| center8-k2@14 | 4.590645 | 98.5580 | 7283 | 2541 | +0.022424 [+0.010519, +0.033879] |
| center8-k2@16 | 4.588709 | 98.3674 | 7290 | 2527 | +0.020489 [+0.009889, +0.030676] |

| Mode | WikiText NLL | WikiText Δ [95% CI] | Python NLL | Python Δ [95% CI] |
|---|---:|---:|---:|---:|
| BF16 | 4.396426 | 0 | 5.083603 | 0 |
| Log8-Q14 | 4.402818 | +0.006392 [-0.003057, +0.015654] | 5.067521 | -0.016082 [-0.028209, -0.003302] |
| center8 | 4.434914 | +0.038488 [+0.025509, +0.051840] | 5.104137 | +0.020534 [+0.002433, +0.038915] |
| k2 | 4.423111 | +0.026685 [+0.014016, +0.038980] | 5.088656 | +0.005053 [-0.010088, +0.020349] |
| center8-k2 | 4.412868 | +0.016442 [+0.004027, +0.028593] | 5.112244 | +0.028641 [+0.011318, +0.047640] |
| INT8-full | 4.514850 | +0.118424 [+0.090696, +0.146726] | 5.278129 | +0.194526 [+0.165196, +0.222306] |
| center8-k2@8 | 4.407804 | +0.011378 [-0.001256, +0.023645] | 5.094475 | +0.010872 [-0.004075, +0.025795] |
| center8-k2@10 | 4.414830 | +0.018404 [+0.006799, +0.030398] | 5.092341 | +0.008737 [-0.007956, +0.023705] |
| center8-k2@12 | 4.416520 | +0.020094 [+0.007983, +0.032292] | 5.105309 | +0.021705 [+0.007055, +0.037480] |
| center8-k2@14 | 4.417032 | +0.020606 [+0.004946, +0.035299] | 5.111483 | +0.027880 [+0.016331, +0.038838] |
| center8-k2@16 | 4.415440 | +0.019014 [+0.005793, +0.031716] | 5.108516 | +0.024912 [+0.009673, +0.040339] |

### Residual sweep for center8-k2

| Fraction bits | Δ vs Q20 [95% CI] | Minimum code | Maximum code | Signed bits |
|---:|---:|---:|---:|---:|
| 8 | -0.008241 [-0.017018, +0.000866] | -978151 | 950687 | 21 |
| 10 | -0.003504 [-0.012607, +0.005348] | -3896932 | 3781103 | 23 |
| 12 | +0.001005 [-0.006586, +0.008628] | -15521531 | 15076153 | 25 |
| 14 | +0.002933 [-0.004779, +0.010834] | -62648395 | 60881567 | 27 |
| 16 | +0.000997 [-0.007230, +0.009397] | -250628764 | 243182425 | 29 |
| 20 | 0 | -4019020013 | 3900601810 | 33 |

Paired NLL for k2 minus center8 was -0.012722 [-0.022892, -0.003179]. Adding centering to k2 gave -0.001785 [-0.010745, +0.007038].

## [SmolLM2](R1_FULL_BLOCK_LOG8_64DOC_SMOLLM2.json)

| Mode | NLL | PPL | Agreement | Correct | Δ vs BF16 [95% CI] |
|---|---:|---:|---:|---:|---:|
| BF16 | 2.933903 | 18.8009 | 8192 | 3607 | 0 |
| Log8-Q14 | 2.986444 | 19.8151 | 7193 | 3567 | +0.052541 [+0.045417, +0.059545] |
| center8 | 3.012686 | 20.3420 | 6934 | 3535 | +0.078783 [+0.069421, +0.087899] |
| k2 | 3.010883 | 20.3053 | 6936 | 3530 | +0.076980 [+0.067908, +0.085720] |
| center8-k2 | 3.010390 | 20.2953 | 6940 | 3529 | +0.076487 [+0.067482, +0.085581] |
| INT8-full | 3.070175 | 21.5457 | 6603 | 3486 | +0.136272 [+0.123608, +0.148421] |
| center8-k2@8 | 3.007459 | 20.2359 | 6950 | 3558 | +0.073556 [+0.064206, +0.083095] |
| center8-k2@10 | 3.003118 | 20.1483 | 6948 | 3562 | +0.069215 [+0.060736, +0.077445] |
| center8-k2@12 | 3.008007 | 20.2470 | 6929 | 3543 | +0.074104 [+0.063813, +0.084262] |
| center8-k2@14 | 3.005394 | 20.1942 | 6925 | 3541 | +0.071490 [+0.063008, +0.079741] |
| center8-k2@16 | 3.005578 | 20.1979 | 6946 | 3524 | +0.071675 [+0.062831, +0.080424] |

| Mode | WikiText NLL | WikiText Δ [95% CI] | Python NLL | Python Δ [95% CI] |
|---|---:|---:|---:|---:|
| BF16 | 2.763656 | 0 | 3.444646 | 0 |
| Log8-Q14 | 2.809282 | +0.045626 [+0.036726, +0.054185] | 3.517933 | +0.073287 [+0.061758, +0.084976] |
| center8 | 2.836019 | +0.072363 [+0.060561, +0.083860] | 3.542688 | +0.098042 [+0.085313, +0.111938] |
| k2 | 2.830529 | +0.066873 [+0.055984, +0.077287] | 3.551943 | +0.107298 [+0.091714, +0.123649] |
| center8-k2 | 2.832775 | +0.069119 [+0.058204, +0.080039] | 3.543236 | +0.098590 [+0.083045, +0.113884] |
| INT8-full | 2.883543 | +0.119887 [+0.105578, +0.133681] | 3.630074 | +0.185428 [+0.159480, +0.211856] |
| center8-k2@8 | 2.828839 | +0.065184 [+0.053396, +0.076826] | 3.543319 | +0.098674 [+0.084217, +0.113079] |
| center8-k2@10 | 2.825208 | +0.061552 [+0.051599, +0.071196] | 3.536849 | +0.092203 [+0.075510, +0.108336] |
| center8-k2@12 | 2.829421 | +0.065765 [+0.052942, +0.078020] | 3.543767 | +0.099121 [+0.082689, +0.115629] |
| center8-k2@14 | 2.829132 | +0.065476 [+0.054915, +0.075833] | 3.534178 | +0.089533 [+0.077009, +0.100945] |
| center8-k2@16 | 2.827613 | +0.063957 [+0.052632, +0.074878] | 3.539473 | +0.094827 [+0.083924, +0.105716] |

### Residual sweep for center8-k2

| Fraction bits | Δ vs Q20 [95% CI] | Minimum code | Maximum code | Signed bits |
|---:|---:|---:|---:|---:|
| 8 | -0.002931 [-0.009183, +0.003333] | -3778820 | 2046491 | 23 |
| 10 | -0.007272 [-0.012578, -0.001996] | -15114078 | 8196980 | 25 |
| 12 | -0.002383 [-0.008363, +0.003456] | -61709755 | 33484862 | 27 |
| 14 | -0.004997 [-0.010319, +0.000246] | -240659355 | 130544511 | 29 |
| 16 | -0.004812 [-0.010307, +0.000606] | -958670310 | 519864390 | 31 |
| 20 | 0 | -15829679406 | 8585012717 | 35 |

Paired NLL for k2 minus center8 was -0.001803 [-0.007266, +0.003721]. Adding centering to k2 gave -0.000492 [-0.006681, +0.005729].

## [Pythia](R1_FULL_BLOCK_LOG8_64DOC_PYTHIA.json)

| Mode | NLL | PPL | Agreement | Correct | Δ vs BF16 [95% CI] |
|---|---:|---:|---:|---:|---:|
| BF16 | 3.287739 | 26.7823 | 8192 | 3216 | 0 |
| Log8-Q14 | 3.299153 | 27.0897 | 7407 | 3222 | +0.011414 [+0.006660, +0.016251] |
| center8 | 3.345310 | 28.3694 | 6939 | 3171 | +0.057571 [+0.046947, +0.068073] |
| k2 | 3.377817 | 29.3067 | 6733 | 3139 | +0.090078 [+0.079381, +0.100494] |
| center8-k2 | 3.318660 | 27.6233 | 7148 | 3205 | +0.030920 [+0.022467, +0.039305] |
| INT8-full | 3.447503 | 31.4218 | 6420 | 3068 | +0.159764 [+0.145644, +0.173254] |
| center8-k2@8 | 3.322724 | 27.7358 | 7114 | 3222 | +0.034985 [+0.027380, +0.042372] |
| center8-k2@10 | 3.317708 | 27.5970 | 7102 | 3227 | +0.029968 [+0.021831, +0.038015] |
| center8-k2@12 | 3.318547 | 27.6202 | 7089 | 3229 | +0.030807 [+0.022301, +0.039183] |
| center8-k2@14 | 3.319596 | 27.6492 | 7100 | 3193 | +0.031856 [+0.024039, +0.039501] |
| center8-k2@16 | 3.318442 | 27.6173 | 7120 | 3226 | +0.030702 [+0.021907, +0.039616] |

| Mode | WikiText NLL | WikiText Δ [95% CI] | Python NLL | Python Δ [95% CI] |
|---|---:|---:|---:|---:|
| BF16 | 3.150390 | 0 | 3.699789 | 0 |
| Log8-Q14 | 3.159257 | +0.008867 [+0.003697, +0.013832] | 3.718844 | +0.019055 [+0.006624, +0.031395] |
| center8 | 3.200299 | +0.049909 [+0.036881, +0.062534] | 3.780342 | +0.080554 [+0.063508, +0.098151] |
| k2 | 3.243157 | +0.092767 [+0.079034, +0.106046] | 3.781799 | +0.082010 [+0.069209, +0.096604] |
| center8-k2 | 3.178200 | +0.027810 [+0.017685, +0.037777] | 3.740038 | +0.040250 [+0.024722, +0.054981] |
| INT8-full | 3.310459 | +0.160070 [+0.142877, +0.176671] | 3.858634 | +0.158845 [+0.135209, +0.181004] |
| center8-k2@8 | 3.182417 | +0.032027 [+0.023148, +0.040573] | 3.743646 | +0.043857 [+0.029877, +0.057156] |
| center8-k2@10 | 3.178970 | +0.028580 [+0.018851, +0.038338] | 3.733922 | +0.034134 [+0.019260, +0.048033] |
| center8-k2@12 | 3.177639 | +0.027249 [+0.016927, +0.037344] | 3.741269 | +0.041481 [+0.027709, +0.054874] |
| center8-k2@14 | 3.179084 | +0.028694 [+0.019384, +0.038032] | 3.741131 | +0.041342 [+0.027585, +0.054737] |
| center8-k2@16 | 3.177957 | +0.027567 [+0.016535, +0.038921] | 3.739897 | +0.040108 [+0.026879, +0.052376] |

### Residual sweep for center8-k2

| Fraction bits | Δ vs Q20 [95% CI] | Minimum code | Maximum code | Signed bits |
|---:|---:|---:|---:|---:|
| 8 | +0.004065 [-0.001749, +0.009892] | -163492 | 96560 | 19 |
| 10 | -0.000952 [-0.006139, +0.004363] | -654275 | 386880 | 21 |
| 12 | -0.000113 [-0.005083, +0.004724] | -2599138 | 1534993 | 23 |
| 14 | +0.000936 [-0.004870, +0.006778] | -10431314 | 6155965 | 25 |
| 16 | -0.000218 [-0.005286, +0.004873] | -41885472 | 24765005 | 27 |
| 20 | 0 | -668205518 | 394464436 | 31 |

Paired NLL for k2 minus center8 was +0.032507 [+0.022848, +0.042107]. Adding centering to k2 gave -0.059158 [-0.069597, -0.048702].

## Offline reproduction

Use the dependencies and corpus in [Decision 1A](R1_Q14_MULTI_MODEL.md#reproduce-locally). Run from the repository root with local checkpoints. The validation preset selects the three fixes and both controls plus INT8 and defaults to the six requested widths.

```bash
export PYTHONPATH=/tmp/r1-timing.DRR1XM/lib HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=""
export OMP_WAIT_POLICY=PASSIVE OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 OPENBLAS_NUM_THREADS=1
export MALLOC_ARENA_MAX=2 TOKENIZERS_PARALLELISM=false
validate_block() {
    .venv/bin/python -m experiments.eml_lm_scaling.r1_full_block_log8 "$2" "$1" \
        "/tmp/R1_FULL_BLOCK_LOG8_64DOC_$1.json" --pairs 0 --validation
}
validate_block FULL /tmp/r1-timing.DRR1XM/model
validate_block SMOLLM2 /tmp/q14multi/SmolLM2-360M
validate_block PYTHIA /tmp/q14multi/pythia-410m
```

Use one writer per output. Rerun the command to resume from the adjacent .progress.json file. Atomic replacement preserves predictions and batch ranges after each mode and batch. The runner rejects a changed plan and rebuilds packed weights in memory. The [original subset runner](../../tests/fixtures/q14/subset_block.py.txt) preserves the earlier report fingerprint.
