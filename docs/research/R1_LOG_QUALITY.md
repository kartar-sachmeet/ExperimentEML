# DeepSeek-R1-Distill-Qwen-1.5B · local precision comparison

## Results · 19 December 2026

**R1 preserved every greedy choice.** Log12 was the closest reduced log grid by logit error and agreement. At equal packed size, INT8 weights tracked the baseline more closely than Log8 weights. Quantizing projection inputs reversed that ordering. Log8+A had the lowest observed loss, but a difference of 0.00243 nats on eight passages gives little evidence of a general quality gain.

| Format | NLL | PPL | Agree /319 | Correct /319 | Logit rel L2 | Max gap | Tasks /14 | Task agree /14 | Packed bytes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BF16 | 3.478756921 | 32.419397 | 319 | 135 | 0 | 0 | 8 | 14 | 3,554,176,000 |
| INT8 W | 3.481732479 | 32.516007 | 313 | 135 | 0.04210488 | 0.8637667 | 8 | 14 | 2,013,794,816 |
| INT8 W+A | 3.592914201 | 36.339823 | 276 | 131 | 0.2223418 | 8.585825 | 7 | 13 | 2,013,794,816 |
| Log8 W | 3.477793775 | 32.388188 | 305 | 138 | 0.08490972 | 1.606354 | 8 | 13 | 2,013,794,816 |
| Log8 W+A | 3.476323824 | 32.340613 | 299 | 143 | 0.1175906 | 2.036923 | 8 | 14 | 2,013,794,816 |
| Log10 W | 3.478821221 | 32.421482 | 314 | 134 | 0.01947756 | 0.3594942 | 8 | 14 | 2,399,687,168 |
| Log10 W+A | 3.484865634 | 32.618044 | 313 | 135 | 0.02727785 | 0.496027 | 8 | 14 | 2,399,687,168 |
| Log12 W | 3.479467178 | 32.442431 | 316 | 135 | 0.004889435 | 0.09271407 | 8 | 14 | 2,785,579,520 |
| Log12 W+A | 3.478655384 | 32.416106 | 316 | 135 | 0.006939897 | 0.1256485 | 8 | 14 | 2,785,579,520 |
| R1 W | 3.478756896 | 32.419396 | 319 | 135 | 7.680561e-07 | 2.503395e-05 | 8 | 14 | 3,168,283,648 |

For `(2+1)*2=`, BF16 predicted `6` and INT8 W+A predicted a space followed by `(`. For `3*3=`, BF16 predicted `8` and Log8 W predicted `1`. Both missed `9`. All ten rows completed the French capital prompt with Paris and predicted `>>>` on the first Python print probe instead of the expected digit. Equal task totals can hide changed errors.

## Reference checks and limits

An unmodified, isolated Hugging Face BF16 forward and the packed FP32 baseline both chose token 20 (`5`) for `2+3=`. Relative logit L2 against native BF16 was **0.13943243**. All table comparisons use the common FP32 arithmetic baseline. Native BF16 quality over the entire corpus remains unmeasured.

For 32 paired 16-element slices from the first query projection, the runner used the [tile test reference](../../tests/test_r1_tile.py) on [PE](../../hardware/r1_local/pe.sv) codes. Each pair uses the first 16 coordinates of one normalized hidden state and one checkpoint row, with separate absolute maxima. Relative L2 below compares the vector of dots to FP64 products before encoding. Q14 uses integer INT8 products, shifted Log8 coefficients or truncated BF16 products. The decoded column uses FP32 accumulation after encoding both operands.

| Mode | Q14 reference | Decoded |
|---|---:|---:|
| BF16 | 0.001638318 | 0.001693022 |
| INT8 | 0.010063055 | 0.010063066 |
| Log8 | 0.026061591 | 0.026065312 |

These short dots do not establish full-width accumulation accuracy. No RTL or physical device ran. The study covers one checkpoint and short contexts. It cannot establish generation quality over long rollouts, throughput or energy.

Full CPU run with two threads took 204.410244 s including hash checks, loading and the native probe. Peak process RSS was 4,630,892 KiB. The JSON retains unrounded values.

## Protocol

[Runner and fixed inputs](../../experiments/eml_lm_scaling/r1_log_quality.py) · [Full measurements and predictions](R1_LOG_QUALITY.json) · [Tests](../../tests/test_r1_log_quality.py)

The run uses the [pinned checkpoint and tokenizer](../../experiments/eml_lm_scaling/deepseek_r1.py) with hash and configuration checks. Eight locally authored passages cover prose, arithmetic, instructions and Python. They were held out from fitting and format selection. Pretraining overlap is unknown. Each starts with the tokenizer's BOS. Position IDs reset and a block causal mask isolates each sequence. All 319 text targets receive their true prefix, with no added EOS. NLL is mean natural-log loss over tokens in the full vocabulary. Perplexity is its exponential. Greedy agreement counts identical argmax IDs at those positions. Numeric error uses the entire text logit matrix, with relative L2 defined as the Frobenius norm of the difference divided by the baseline norm.

The 14 additional prompts have single-token expected answers. The first six repeat the existing short probes for continuity. The others cover arithmetic, Python, a sequence and factual completions. Each gets one greedy prediction. Neither prompts nor answers contribute to text loss. These are raw completions without a chat template, reasoning trace or answer extraction. A model can agree with the baseline and still miss the answer.

## Arithmetic and storage

All model rows use the Hugging Face eager graph with original BF16 parameters, FP32 hidden states and FP32 projection arithmetic. BF16 denotes the source weights. The runner replaces the linear calls, decoding at most 4,096 output rows at a time. The 196 attention and MLP matrices plus the untied output head contain 1,543,569,408 weights. Embeddings, norm weights and biases retain their 233,518,592 BF16 values. The W rows change projection weights only. In W+A the input to every projection, including the head, also undergoes row scaling, encoding and decoding per token. Attention score products, softmax, residuals, norms and nonlinearities stay floating point. The paired variants share decoded weights, with independent batch entries.

* [Local encoder](../../hardware/r1_local/accuracy.py) and [tile array fixture](../../hardware/r1_tile/array_bench.py) define the 8-bit convention. Divide each row by its absolute maximum, using scale one for a zero row. INT8 rounds 128 times the normalized value to nearest even, clips to [−128,127] and divides by 128. Log8 reserves magnitude zero, flushes magnitudes below 2⁻¹⁶·⁷⁵ and rounds 1 − 8 log₂|x| to [1,127] after flooring |x| at 2⁻¹⁶. Decode with sign times 2^((1−code)/8). Restore the row scale. The older [precision sweep](../../hardware/r1_local/precision.py) uses a different grid on [−11,−1] in log₂ space.
* Log10 and Log12 are software extensions using 32 and 128 steps per octave with the same flush threshold and upper codes 511 and 2047. No corresponding tile implementation is assumed.
* R1 uses the existing [14-bit compressor](../../experiments/eml_lm_scaling/qwen_compact.py) and [linear decoder](../../experiments/eml_lm_scaling/qwen_prepacked.py) after Q32.32 rounding. A lookup checks exact recovery over every in-range BF16 bit pattern. This isolates transport loss. The integer engine's logarithm lookup, dynamic activation encoding, reduction and fixed-point nonlinearities are outside this comparison.
* Storage is ideal packed parameter bytes including four bytes per output row for 797,056 scales in INT8 and Log8/10/12. It excludes file headers, padding, hardware tables, peak metadata, KV cache and working memory. No converted checkpoint was written.

## Reproduce offline

From the repository root with the supplied local environment, run the two commands sequentially.

```bash
export PYTHONPATH=/tmp/r1-timing.DRR1XM/lib HF_HUB_OFFLINE=1 OMP_NUM_THREADS=2
export CUDA_VISIBLE_DEVICES="" MKL_NUM_THREADS=2 TOKENIZERS_PARALLELISM=false PYTHONDONTWRITEBYTECODE=1
.venv/bin/python -m experiments.eml_lm_scaling.r1_log_quality /tmp/r1-timing.DRR1XM/model --smoke
.venv/bin/python -m experiments.eml_lm_scaling.r1_log_quality /tmp/r1-timing.DRR1XM/model
.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_r1_log_quality.py
```

Smoke scored 41 targets at NLL 4.9428958104 and perplexity 140.1755843074 in 23.060682 s with 3,721,956 KiB peak RSS. Its isolated FP32 first-task logits differed from the packed result by 1.74907 × 10⁻⁶ relative L2. Smoke uses the first passage and first task with BF16 weights and prints its result. The full run writes the linked JSON. Both check Linux MemAvailable before loading and before each format, waiting below 16 GiB.
