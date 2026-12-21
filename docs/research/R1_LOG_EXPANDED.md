# DeepSeek-R1-Distill-Qwen-1.5B · Log8 and INT8 on 64 documents

[Measurements and document scores](R1_LOG_EXPANDED.json) · [Runner](../../experiments/eml_lm_scaling/r1_log_expanded.py) · [Tests](../../tests/test_r1_log_expanded.py) · [319-token pilot](R1_LOG_QUALITY.md)

## Results · 19 December 2026

**With quantized projection inputs, Log8 reduced loss relative to both INT8 conventions in both domains.** Across 8,192 tokens, Log8 W+A beat pilot INT8 W+A on 45 of 64 documents and symmetric INT8 W+A on 44. It still cost 0.01399 nats/token versus the FP32 baseline (95% paired interval +0.00527 to +0.02247). The pilot's slight loss improvement over baseline did not repeat.

Log8 W+A matched 449 more baseline top choices than pilot INT8 W+A, yet got only 11 more actual targets right. Agreement measures fidelity. This small accuracy difference gives little basis for a claim about downstream task performance.

**With weights alone, INT8 led on aggregate loss and agreement.** The loss advantage came from WikiText. On Python the point estimate favored Log8 and the interval spanned zero. For follow-up, prioritize Log8 for matched W+A arithmetic tests and retain INT8 for weight-only comparisons.

### Scores

NLL is in nats per token. Agreement and accuracy show counts and percentages. A bare 8-bit name means weights only. +A includes projection inputs.

| Sample | Format | NLL | Perplexity | Top-1 agreement | Next-token accuracy |
|---|---|---:|---:|---:|---:|
| All | BF16 | 4.568220 | 96.3724 | 8,192 (100.00%) | 2,556 (31.20%) |
| All | INT8 | 4.561640 | 95.7404 | 7,926 (96.75%) | 2,556 (31.20%) |
| All | INT8+A | 4.621707 | 101.6675 | 6,971 (85.10%) | 2,540 (31.01%) |
| All | Log8 | 4.573362 | 96.8692 | 7,657 (93.47%) | 2,551 (31.14%) |
| All | Log8+A | 4.582206 | 97.7298 | 7,420 (90.58%) | 2,551 (31.14%) |
| All | Sym127+A | 4.618033 | 101.2946 | 6,958 (84.94%) | 2,531 (30.90%) |
| WikiText | BF16 | 4.396426 | 81.1603 | 6,144 (100.00%) | 1,939 (31.56%) |
| WikiText | INT8 | 4.384527 | 80.2003 | 5,940 (96.68%) | 1,938 (31.54%) |
| WikiText | INT8+A | 4.445353 | 85.2300 | 5,241 (85.30%) | 1,925 (31.33%) |
| WikiText | Log8 | 4.401876 | 81.6038 | 5,760 (93.75%) | 1,940 (31.58%) |
| WikiText | Log8+A | 4.408310 | 82.1306 | 5,591 (91.00%) | 1,933 (31.46%) |
| WikiText | Sym127+A | 4.445161 | 85.2136 | 5,207 (84.75%) | 1,915 (31.17%) |
| Python | BF16 | 5.083603 | 161.3544 | 2,048 (100.00%) | 617 (30.13%) |
| Python | INT8 | 5.092981 | 162.8747 | 1,986 (96.97%) | 618 (30.18%) |
| Python | INT8+A | 5.150769 | 172.5641 | 1,730 (84.47%) | 615 (30.03%) |
| Python | Log8 | 5.087819 | 162.0361 | 1,897 (92.63%) | 611 (29.83%) |
| Python | Log8+A | 5.103894 | 164.6618 | 1,829 (89.31%) | 618 (30.18%) |
| Python | Sym127+A | 5.136652 | 170.1452 | 1,751 (85.50%) | 616 (30.08%) |

### Paired loss differences

Negative values favor the first format. Brackets give 95% paired document bootstrap intervals. The JSON also includes every comparison against BF16 by domain.

| Sample | First minus second | Δ nats/token | 95% interval | Documents with lower loss for first |
|---|---|---:|---:|---:|
| All | INT8 minus BF16 | -0.006580 | [-0.009320, -0.003843] | 44/64 |
| All | INT8+A minus BF16 | +0.053487 | [+0.040037, +0.066896] | 11/64 |
| All | Log8 minus BF16 | +0.005142 | [-0.000843, +0.011077] | 24/64 |
| All | Log8+A minus BF16 | +0.013986 | [+0.005268, +0.022469] | 18/64 |
| All | Sym127+A minus BF16 | +0.049813 | [+0.036682, +0.063142] | 13/64 |
| All | Log8 minus INT8 | +0.011722 | [+0.005514, +0.018004] | 20/64 |
| All | Log8+A minus INT8+A | -0.039501 | [-0.056549, -0.022110] | 45/64 |
| All | Log8+A minus Sym127+A | -0.035827 | [-0.052316, -0.019249] | 44/64 |
| WikiText | Log8 minus INT8 | +0.017349 | [+0.009503, +0.024559] | 10/48 |
| WikiText | Log8+A minus INT8+A | -0.037043 | [-0.058134, -0.016830] | 32/48 |
| WikiText | Log8+A minus Sym127+A | -0.036850 | [-0.057420, -0.017196] | 33/48 |
| Python | Log8 minus INT8 | -0.005162 | [-0.015465, +0.006171] | 10/16 |
| Python | Log8+A minus INT8+A | -0.046875 | [-0.076747, -0.016617] | 13/16 |
| Python | Log8+A minus Sym127+A | -0.032758 | [-0.063157, -0.003335] | 11/16 |

### Run cost

The single CPU process ran at nice 10 with two compute threads. Smoke completed all variants on 256 targets in 104.35 s with 4,044,804 KiB peak RSS. Its isolated second-document FP32 logits passed the batched comparison (rtol 1e−4, atol 5e−4). The full run took 1,569.88 s through the final scoring pass, including hash checks and loading, with **4,487,632 KiB peak RSS (4.28 GiB)**. This excludes final bootstrap and report writing. A completed resume skipped every scoring pass and reproduced the same JSON byte for byte. W and W+A share weight decoding in the transformer, and timing includes host overhead and contention. Group times cannot establish per-format inference speed.

## Frozen protocol

Before scoring, the runner fixes 64 distinct sequences and saves a manifest with SHA-256 hashes of their first 129 token IDs (little-endian int32, including BOS). Each contributes 128 true next tokens, with no added EOS, chat formatting, generated history or calibration. A document occupies its own batch row. Causal attention and positions 0–127 restart for each row. All six variants see exactly the same prefixes. The first article and first file also serve as smoke checks. No formats, prompts, scales or selection rules were tuned on the results.

* **WikiText-2 raw test** contributes 6,144 tokens. Take the first 48 article bodies in [Salesforce/wikitext at b08601e](https://huggingface.co/datasets/Salesforce/wikitext/tree/b08601e04326c79dfdd32d625aee71d232d685c3/wikitext-2-raw-v1). The JSON source field is the zero-based title row. Split at single-level titles, excluding equation fragments at rows 2148 and 2150. Concatenate the raw body rows verbatim, trim outside whitespace and tokenize. This opening-only subset with fresh contexts has a different perplexity protocol from a continuous full-split evaluation.
* **Python** contributes 2,048 tokens. Take the lexicographically first 16 top-level `eml/*.py` files excluding `__init__.py` at Git revision `47cd46ab7e8db6d5f5615571f039c9dd3d282cc6`. Keep file headers, comments and docstrings. The runner verifies a combined SHA-256 manifest of the working files against that revision. These files share a repository and sometimes subject matter. This is a second domain with limited independence and coverage of executable code.

The pilot passages and task prompts are excluded. Pretraining overlap is unknown. Openings favor particular styles and topics. Document resampling cannot correct for convenience sampling or dependencies between related files.

## Metrics and arithmetic

Each document stores summed full-vocabulary cross entropy in nats, baseline argmax matches and true target hits for every format. Divide loss differences by 128 for individual paired document effects. Pool sums over tokens before exponentiating mean loss for perplexity. For each comparison, resample whole documents with replacement using the same sampled indices for both formats. Keep domain counts fixed in the aggregate (75% WikiText, 25% Python). Intervals use the 2.5th and 97.5th percentiles of 10,000 draws with NumPy seed 20261219. These are descriptive, pointwise intervals without multiplicity adjustment. They quantify variation across these documents only.

The [pilot encoders](../../experiments/eml_lm_scaling/r1_log_quality.py) operate on FP32 rows scaled by their absolute maxima (one for zero rows). INT8 rounds normalized values times 128 to nearest even and clips to [−128, 127] before dividing by 128. Log8 uses eight steps per octave, a reserved zero, a flush threshold of 2⁻¹⁶·⁷⁵ and magnitude codes 1–127. Sym127 uses nearest-even rounding with divisor 127 and symmetric limits ±127 for both operands. All restore the row scale. W changes the 196 attention and MLP weights and the untied head. W+A also encodes each input token vector at each of those projections. BF16 denotes original checkpoint weights promoted for FP32 arithmetic. The eager graph keeps embeddings, norms and biases from the checkpoint and uses floating-point attention, nonlinearities and residuals. These are decoded FP32 proxies. Native BF16 inference, fixed-point reductions, hardware throughput, energy, free generation and reasoning quality remain unmeasured.

Ideal packed parameter storage is 3,554,176,000 bytes at BF16 and 2,013,794,816 bytes in each 8-bit variant. The latter counts 1,543,569,408 one-byte weights, 797,056 four-byte scales and 233,518,592 other BF16 parameters. This excludes transient activation scales, working memory, headers, padding, tables and KV cache. The runner decodes up to 4,096 output rows at a time and computes head logits for at most eight documents per call. It writes no converted checkpoint.

## Reproduce

From the repository root, use the pinned local model and environment below. Only the one-time public data preparation needs network access. Skip preparation when the two verified data files are already present.

```bash
export D="$HOME/.local/share/r1-direct32/20261219-quality-large"
mkdir -p "$D"
(
  set -e
  cd "$D"
  curl -q -fsSL https://huggingface.co/datasets/Salesforce/wikitext/resolve/b08601e04326c79dfdd32d625aee71d232d685c3/wikitext-2-raw-v1/test-00000-of-00001.parquet -o test.parquet
  curl -q -fsSL https://registry.npmjs.org/hyparquet/-/hyparquet-1.17.0.tgz -o reader.tgz
  echo 'f28d6f1e796ec3c89cdde7f9bc8c7ddaf8f8c17eee7480e76ceb184249edd2ec  reader.tgz' | sha256sum -c -
  tar xzf reader.tgz
  nice -n 10 node --v8-pool-size=1 --input-type=module <<'JS'
import {parquetReadObjects} from './package/src/index.js'
import fs from 'node:fs'
const data = await parquetReadObjects({file:fs.readFileSync('test.parquet').buffer})
fs.writeFileSync('rows.json', JSON.stringify(data.map(r => r.text)))
JS
)
export PYTHONPATH=/tmp/r1-timing.DRR1XM/lib HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=""
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MALLOC_ARENA_MAX=2
export TOKENIZERS_PARALLELISM=false PYTHONDONTWRITEBYTECODE=1
tests=(tests/test_r1_log_quality.py tests/test_r1_log_expanded.py)
runner=(nice -n 10 .venv/bin/python -m experiments.eml_lm_scaling.r1_log_expanded /tmp/r1-timing.DRR1XM/model)
nice -n 10 .venv/bin/python -m pytest -q -p no:cacheprovider "${tests[@]}" -k 'not expanded_evidence'
"${runner[@]}" --smoke
"${runner[@]}"
nice -n 10 .venv/bin/python -m pytest -q -p no:cacheprovider "${tests[@]}"
```

The runner verifies model, tokenizer, Parquet and extracted row hashes. The Parquet SHA-256 is `5f1bea067869d04849c0f975a2b29c4ff47d867f484f5010ea5e861eab246d91`. Before loading, between format groups and before head blocks, it waits while Linux MemAvailable is below 16 GiB. Under `$D`, `plan.json` records the frozen inputs, `progress.json` atomically records completed format groups and baseline IDs, and `summary.json` mirrors the finished report. Smoke uses separate files. Repeating the command reuses completed groups after checking the plan, runner and pilot hashes. For a fresh run, archive the progress file first.
