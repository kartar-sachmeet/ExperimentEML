# DeepSeek V4.1 Flash at toy scale in EML

Across two random weight seeds, signed-log EML and a dense float64 transcription agreed on every checked discrete choice. The largest main-logit difference was **1.27 × 10⁻¹⁴**. This checks numerical agreement on synthetic inputs. It says nothing about pretrained quality, hardware cost or throughput.

[Recorded results](v41_results.json) include the inputs, shapes, seeds, source hashes, per-run errors and execution counts. [The model](../../experiments/eml_lm_scaling/v41_reference.py) shares control flow between arithmetic backends. [The tests](../../tests/test_v41_reference.py) also check selected operations independently to catch errors shared by both paths.

## What ran

Each seed (41 and 42) used two sequences of 13 token IDs, a five-token prefill and eight teacher-forced single-token steps. The odd split leaves a partial compression group and wraps the four-slot window. The model has width 32, vocabulary 48, six backbone layers, four heads, four residual streams and 20 Sinkhorn iterations.

- **MoE** selects two of eight experts from square-root softplus scores plus bias. It normalizes the original selected scores, multiplies by 1.5 and adds one shared expert. The independent test evaluates every expert and forces both a routing bias and active SwiGLU clamps. Neither default run hit the limit of 10.
- **Sparse attention** combines a causal window with up to three compressed entries per query. Layers 1 and 2 share ratio-two channelwise pooling, keys and indices. Layer 3 creates ratio-one keys and selects two blocks of two, including the newest block. Layer 4 rescores within those candidates. Attention uses shared K and V, a learned sink, inverse rotary output and grouped projection. Tests check group completion, candidate membership, cache reuse and the online softmax including an entirely masked row.
- **Causal encoding and decoding** split the official causal LM at the vocabulary head. `encode` returns the collapsed residual states and draft features. `decode` applies RMSNorm and vocabulary projection at every position. There is no separate text encoder or encoder-decoder cross-attention in this path. The checks compare incremental EML with full-sequence evaluation and change all tokens after position five to test prefix independence. A separate test starts with one token.
- **DSpark** uses one draft layer, a three-token block, two of four experts and features from layers 4 and 5. Prefill seeds the main-feature cache. Draft queries can see the entire draft block, including later noise slots. A perturbation test confirms this dependency. Markov-biased greedy selection proceeds sequentially. The draft stage does not feed generated tokens back into the teacher-forced backbone.

## Measurements

Maximum absolute differences across both runs, rounded to three significant digits. The float64 acceptance threshold was 1e-10 with zero relative tolerance. Masked infinities must match and are omitted from finite maxima.

| Comparison | Maximum |
| --- | ---: |
| Routed weights | 2.00e-15 |
| MoE output including shared expert | 2.66e-14 |
| Index scores | 1.24e-13 |
| Attention output | 1.55e-14 |
| Causal pre-head states | 7.28e-14 |
| Vocabulary logits | 1.27e-14 |
| Cached EML logits vs full dense logits | 1.62e-14 |
| Prefix logits after suffix change, dense / EML | 4.11e-15 / 0 |
| Draft logits / confidence | 2.95e-14 / 2.80e-14 |

Per seed, exact comparisons covered 26 main greedy IDs, 408 expert indices, 292 compressed slots (including padding), 202 candidate flags and 64 draft IDs (including 16 starting IDs). Including drafts, each run evaluated 408 routed rows out of 1,440 possible, plus 204 shared rows. The counts describe executed toy operations. Signed-log term counts include broadcast elements and masked work.

## Arithmetic and limits

The tensor implementation reconstructs signed products and quotients with exp and sums or differences of log magnitudes. It uses log-sum-exp for attention and pooling, and log1p for stable softplus tails. Sums, sign handling, comparisons, masking, indexing, cache operations and rotary table construction use host arithmetic. Stable ties prefer lower indices. Upstream top-k tie order can differ. Extreme inputs and low-precision rounding can change decisions.

[Atomic replay](../../experiments/eml_lm_scaling/v41_atomic.py) separately compiles five fixed examples through the repository's exp-minus-log gates. At 256 bits the largest Arb radius was 4.18e-41 or less and the largest midpoint difference from float64 was 2.23e-16 or less. Gate counts were 1,290 for router weights, 1,551 for sink attention, 684 for pooling, 2,092 for a two-stream three-iteration Sinkhorn split and 1,183 for a weighted clamped expert. Branch choices are external. Those radii bound the gate evaluations only. The whole network runs in signed-log float64 and has no end-to-end interval certificate.

No official code or weights were executed. The release has 40 backbone and three draft layers, width 5,120 and top-six routing over 384 experts. This experiment omits checkpoint loading, FP8/FP4 and BF16 effects, distributed execution, Engram, vision, training, nonzero-temperature sampling and speculative acceptance. Shared control flow leaves room for shared transcription errors.

## Official sources and local reproduction

The local Hugging Face metadata identifies revision `1589ebaad349c28fa53ee02584ff0b48c1728522`. The driver checks eight flattened files against recorded SHA-256 values and checks the released dimensions against the inference configuration.

- [Model configuration](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214/blob/1589ebaad349c28fa53ee02584ff0b48c1728522/config.json) and [inference dimensions](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214/blob/1589ebaad349c28fa53ee02584ff0b48c1728522/inference/config.json)
- [Official model](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214/blob/1589ebaad349c28fa53ee02584ff0b48c1728522/inference/model.py) lines 368–791 for attention, 794–906 for MoE and 950–1285 for residual streams, draft and main paths
- [Official kernels](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214/blob/1589ebaad349c28fa53ee02584ff0b48c1728522/inference/kernel.py) lines 310–474 for sparse attention and Sinkhorn
- [Inference guide](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214/blob/1589ebaad349c28fa53ee02584ff0b48c1728522/inference/README.md) and [generation driver](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214/blob/1589ebaad349c28fa53ee02584ff0b48c1728522/inference/generate.py)

Run from the repository root. Only report generation requires the local source snapshot.

```sh
export OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=''
.venv/bin/python -m pytest -q tests/test_v41*.py
.venv/bin/python -m experiments.eml_lm_scaling.v41_report --source /tmp/v41_hf/src > docs/research/v41_results.json
```
