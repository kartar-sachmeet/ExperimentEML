# DeepSeek-R1-Distill-Qwen-1.5B on 96 forced-choice questions

[Questions, logits and results](R1_REASONING.json) · [Runner](../../experiments/eml_lm_scaling/r1_reasoning.py) · [Checks](../../tests/test_r1_reasoning.py) · [Earlier next-token evaluation](R1_LOG_EXPANDED.md)

## Results · 19 December 2026

**This test does not resolve a winner between Log8+A and INT8+A.** Log8+A answered one more question correctly and had slightly higher loss. Ten answers were right only for Log8+A in that pair, nine only for INT8+A. The paired intervals include zero. The [earlier next-token advantage](R1_LOG_EXPANDED.md) for Log8+A gives little guidance on these forced choices.

Each cell shows correct answers, accuracy and mean answer loss in nats. Lower loss is better.

| Set | BF16 source | INT8+A | Log8+A |
|---|---:|---:|---:|
| All 96 | 28 (29.2%), 1.5643 | 25 (26.0%), 1.5527 | 26 (27.1%), 1.5712 |
| Arithmetic 32 | 9 (28.1%), 1.7492 | 5 (15.6%), 1.7420 | 7 (21.9%), 1.7576 |
| Python 32 | 6 (18.8%), 1.6091 | 8 (25.0%), 1.5765 | 7 (21.9%), 1.6038 |
| Reading 32 | 13 (40.6%), 1.3345 | 12 (37.5%), 1.3396 | 12 (37.5%), 1.3522 |
| Short 48 | 14 (29.2%), 1.5934 | 13 (27.1%), 1.6030 | 13 (27.1%), 1.5883 |
| Extended 48 | 14 (29.2%), 1.5352 | 12 (25.0%), 1.5023 | 13 (27.1%), 1.5541 |

| Paired difference across 96 | Accuracy in percentage points [95% interval] | Loss in nats [95% interval] |
|---|---:|---:|
| INT8+A minus BF16 | −3.13 [−10.42, +4.17] | −0.0116 [−0.0557, +0.0318] |
| Log8+A minus BF16 | −2.08 [−7.29, +2.08] | +0.0069 [−0.0270, +0.0412] |
| Log8+A minus INT8+A | +1.04 [−7.29, +9.38] | +0.0185 [−0.0371, +0.0744] |

**Position bias limits interpretation.** Each mode selected C just four times despite 24 correct C answers. When choices moved, each mode repeated the letter more often than the answer text. Overall loss exceeded the uniform baseline for all modes. Reading was the only domain with lower loss than uniform throughout. These results do not establish preservation or loss of general reasoning ability.

| Mode | Picks A / B / C / D on 96 | Same letter on 24 | Same answer text on 24 | Correct before → after on 24 |
|---|---:|---:|---:|---:|
| BF16 | 33 / 34 / 4 / 25 | 13 | 6 | 6 → 9 |
| INT8+A | 34 / 39 / 4 / 19 | 13 | 6 | 5 → 9 |
| Log8+A | 35 / 38 / 4 / 19 | 15 | 4 | 4 → 9 |

The full run evaluated 7,847 primary prompt tokens and 1,973 control tokens before padding. The 15 mode batches took 1,008.4 seconds in total excluding setup, with peak RSS of 3,656,652 KiB (3.49 GiB). These figures describe this local run only.

## Design

This is a bounded CPU experiment on the next answer letter. It measures neither free-form reasoning nor execution on hardware. The model sees a plain question and four options, with no demonstrations, scratchpad, chat template or sampling. It never runs code. Each prompt starts with BOS and uses this fixed form.

```text
Choose the correct answer.
{question}
A. {first}
B. {second}
C. {third}
D. {fourth}
Answer:
```

The four continuations include one leading space. The runner verifies every concatenation and checks that the suffix is a single token (362, 425, 356, 422 in A–D order). Accuracy uses the largest of these four logits, breaking ties in alphabetical order. Loss is the mean negative log probability of the correct option in nats after normalizing over those four letters. Uniform guessing gives 25% expected accuracy and ln(4) = 1.3863 nats. A fixed letter scores exactly 25% in each domain and level.

### Frozen inputs

A local generator seeded with 19122026 produced 16 distinct questions per domain and level. Each cell has eight of each variant and a shuffled key with four of each letter. Each numeric distractor is a distinct nearby nonnegative integer. Reading distractors come from the passage. All 96 primary items count once. Three smoke items use another seed and are excluded. The tests recover each answer from the displayed text without executing any supplied program. The tasks share templates and may resemble training material. Disjointness concerns the generated questions, with no claim about pretraining overlap.

| Domain | Short | Extended |
|---|---|---|
| Arithmetic | Pack totals after sales or repeated bus pickups, 56–61 tokens | Restocking or simultaneous boarding and exits, 64–68 |
| Python | Indexing plus addition or multiplication, 56–61 | Conditional accumulation or reversal and slicing, 71–85 |
| Reading | Direct lookup in four statements, 60–65 | Join ten people to ten destinations via bag colors in twenty statements, 164–167 |

Levels describe task structure. They have no empirical difficulty calibration. Context lengths include all options. Even the longer passages are short relative to long-context benchmarks.

As a separate diagnostic, the first item encountered for each correct letter in each cell has all options moved one place to the right, wrapping D to A. The 24 rotations preserve the content and change every correct letter. They are excluded from primary comparisons. Comparing the original and rotated answers distinguishes repeating the same letter from retaining the same answer text.

### Matched inference

The runner checks the pinned local model and tokenizer hashes via `deepseek_r1.check`. BF16 denotes BF16-source weights with FP32 projection arithmetic. Both alternatives use the expanded study's `decode` and `linear_rows` on every transformer linear layer, quantizing both weights per output row and activations per token with absolute maximum scales. The output head follows the same rule on the four needed rows. INT8 uses the original asymmetric endpoints (−128 to 127 with divisor 128). Log8 uses the existing signed log grid. Embeddings, biases and normalization follow the prior runner. These are decoded FP32 proxies. They do not measure native accumulation, timing, power or accelerator accuracy.

The 120 prompts are sorted by length and packed into five batches of 39, 35, 26, 14 and 6. Right padding comes after the scored prompt, with an explicit causal mask and no cache. All modes share the exact sequence order, padding and positions. The runner gathers the last real hidden state before scoring. Raw logits, token sequence digests, batch membership, sources and package versions accompany the results.

**Batch sensitivity matters.** The initial smoke test failed an isolated-versus-packed INT8+A tolerance of 0.5 logits (maximum difference 0.8374). After correcting a singular noun in the generator, the final smoke test separately checked the four selected logits against the full head on identical hidden states for all three modes (absolute tolerance 0.0001, relative tolerance 0.00001). It also compared the first prompt alone with its packed version. The maximum absolute differences were 0.000006 for BF16, 0.5910 for INT8+A and 0.2783 for Log8+A. The top letters on that prompt stayed the same. Quantized isolated scores are diagnostic only. Only BF16 has an isolated equivalence assertion. Rebatching can change the results.

### Uncertainty

The JSON includes every pairwise accuracy and loss difference. Each of 10,000 seeded bootstrap replicates resamples questions with replacement within domain and level, retaining the matched modes. Intervals use the 2.5th and 97.5th percentiles. They describe sensitivity to item selection within this template mix and exclude model, template and batching uncertainty. They are pointwise, with no multiple-comparison adjustment. The small number of related templates limits generalization.

## Reproduction

From the repository root with the local CPU runtime and checkpoint available, run the following in a subshell at nice level 10.

```bash
export PYTHONPATH=/tmp/r1-timing.DRR1XM/lib HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=""
export TOKENIZERS_PARALLELISM=false OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
export OPENBLAS_NUM_THREADS=1 MALLOC_ARENA_MAX=2
model=/tmp/r1-timing.DRR1XM/model
.venv/bin/python -m experiments.eml_lm_scaling.r1_reasoning "$model" --smoke
.venv/bin/python -m experiments.eml_lm_scaling.r1_reasoning "$model"
.venv/bin/python -m pytest -q tests/test_r1_reasoning.py
```

The runner waits for 15 GiB available before loading and 10 GiB between mode batches. It writes atomic progress under `~/.local/share/r1-direct32/20261219-reasoning` and skips completed work only for the same plan. The smoke files use the `check-` prefix. The full plan SHA-256 is `61d1c572844817731eafc4c67bb3d5eac43fed7a4f5788f6416b415b475e5beb`. The tests need no checkpoint.
