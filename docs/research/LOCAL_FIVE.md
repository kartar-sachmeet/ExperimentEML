# Where the EML language model loses information

The highest priority is getting the right fact to the answer position. A conventional output layer improves short-text prediction consistently against full EML, but swapping the output layer alone failed to recover bindings from the saved assistant. Keep the conventional layer as a control and train the body with retrieval examples.

## 1. Frozen 100M assistant

We verified the saved Campaign III assistant digest, froze its weights, and extracted the final centered representation at two positions. Each prompt contains three assignments. Between paired prompts the requested value trades places with another value. All values are multiples of ten from 10 to 80. We ask only for the first digit. Both sides must be correct to score a pair.

| Input to classifier | Correct digits out of 96 | Both correct out of 48 pairs |
| --- | ---: | ---: |
| Original model at answer | 13 | 0 |
| New dense layer at answer | 15–16 | 0–1 |
| New EML layer at answer | 16–19 | 1–2 |
| New dense layer at source | 94 | 46 |
| New EML layer at source | 96 | 48 |

The source control sees the digit at its known position. This checks that the probes work. It gives them information the assistant would have to locate itself. Both probes fit all 256 training prompts at the answer position. Neither generalized reliably on disjoint prompts of the same format. This leaves several explanations open, including data scarcity and a more complicated encoding. It rules out easy recovery with the two tested readouts under this training budget.

[Probe and training recipe](../../experiments/eml_lm_scaling/frozen_binding.py) · [Results across three initializations](../../experiments/eml_lm_scaling/frozen_binding.json)

## 2. Can a small model learn distance?

We trained a separate two-head hybrid model from scratch. Each position receives the current and previous byte. Five distinct uppercase keys have adjacent digit values amid random lowercase filler. The final query names one key. Four other keys act as distractors. Training predicts the answer byte over all 256 classes. A fresh test generator swaps two values and checks both answers at 10%, 30%, 50%, 70% and 90% of each length. Each bin has 24 pairs. All seeds see the same evaluation set.

| Attention rule | Training lengths in bytes | Correct pairs at 2,048 bytes for seeds 42, 43, 44 (out of 120 each) |
| --- | --- | --- |
| Both heads favor recent bytes | 128 to 2,048 | 0, 0, 118 |
| One head favors recent bytes | 128 to 2,048 | 120, 120, 120 |
| Both heads distance-neutral | 128 to 2,048 | 120, 120, 120 |
| One head favors recent bytes | 128 only | 120, 120, 120 |

The mixed model also passed every shorter bin. Two shared-penalty seeds failed even at 128 bytes, suggesting a learning problem before extrapolation. The short-only control shows no measurable incremental benefit from the curriculum on this task. All runs use 500 updates and 12 prompts per update. Longer curricula process more bytes. This simple task makes adjacent bindings easy to detect, keeps distractor count fixed and needs only one lookup. It establishes no usable prose window for the 100M model.

[Runner](../../experiments/eml_lm_scaling/distance_pilot.py) · [Per-position results](../../experiments/eml_lm_scaling/distance_pilot.jsonl)

## 3. Matched language training

Each model consumed the same ordered 65,536 byte targets and 4,096 validation targets at length 128. Means below are validation nats per byte over three initialization seeds. Lower is better. All models use AdamW with the same learning rate and clipping. The hybrid changes only the output projection from the full EML model.

| Parameters | Full EML | Hybrid | Standard Transformer |
| ---: | ---: | ---: | ---: |
| 99,456 | 3.0483 | 2.7549 | 2.6533 |
| 272,608 | 2.9676 | 2.7011 | 2.7248 |

The hybrid beat full EML in all six comparisons. The conventional Transformer won at the smaller width and the hybrid won narrowly at the larger width across all three seeds. The hybrid took roughly twice as long to train on this shared CPU as the Transformer. A single data order, short budget and shared learning rate limit conclusions about scaling. There was no GPU or energy comparison.

We then enabled distance-neutral attention on alternating heads in the actual 99,456-parameter hybrid and replayed the identical batches. Mean short-text loss rose from 2.7549 to 2.7655 (+0.38%), slightly worse for each seed. The mixed setting stays opt-in. The next test should measure natural text loss and recall on the **same trained model**, with multi-byte names, varying delimiters, updates, missing facts, increasing distractor density and held-out templates.

[Matched comparison](../../experiments/eml_lm_scaling/hybrid_scale_metrics.json) · [Mixed-head replay](../../experiments/eml_lm_scaling/mixed_transfer.json)

## 4. Cached byte generation

Campaign III now uses a key/value cache by default for the two LogMuP assistant classes. Pass `use_cache=False` to `generate_assistant_reply` for a full replay. Once the window overflows, deeper layers would retain information from discarded text if we simply dropped old keys. Rebuilding preserves the original sliding window behavior. The runner records reserved bytes and rebuild counts.

We timed an untrained 399,988-parameter CPU model with four alternating trials per measurement, including allocation and prompt processing. Generated bytes matched in all measured cases. The second run used CPU affinity after the language experiments ended. Variation under load makes these indicative timings.

| Prefix / window / generated bytes | First speedup | Repeat speedup |
| --- | ---: | ---: |
| 96 / 128 / 32 | 1.87× | 1.99× |
| 480 / 512 / 32 | 7.60× | 5.82× |
| 128 / 128 / 8 | 1.00× | 1.01× |

The 512-byte case reserves 1.125 MiB for keys and values. The overflow case rebuilds seven times. Long prefill remains expensive. The retrieval pilot uses overlapping byte pairs without reducing the sequence length. Learned compression remains open.

[First measurement](../../experiments/eml_lm_scaling/cached_decode_results.json) · [Repeat](../../experiments/eml_lm_scaling/cached_decode_repeat.json)

## 5. FPGA trainer

The [trainer](../../hardware/eml_training/integrated_b1_b2/README.md) reuses the previous forward pass for the first backward tile, prefetches memory beats and overlaps independent transfers. In the 16-step simulation, reads per step fell from 134 to 110, writes stayed at 76, and total cycles fell from 195,242 to 166,032 (14.96%). Both schedules produced identical 16 MiB memory traces. Synthesis added 36 LUTs with no DSPs. The new descriptor schedule requires rebuilt RTL. Routed clock, board throughput and power remain unmeasured.

## Reproduction

Run from the repository root with the pinned local corpus and Campaign III assistant checkpoint. The first two commands print results to standard output. The next two write JSON beside their runners.

```bash
.venv/bin/python -m experiments.eml_lm_scaling.frozen_binding
.venv/bin/python -m experiments.eml_lm_scaling.distance_pilot
.venv/bin/python -m experiments.eml_lm_scaling.hybrid_scale
.venv/bin/python -m experiments.eml_lm_scaling.mixed_transfer
.venv/bin/python -m experiments.eml_lm_scaling.cached_decode_benchmark
taskset -c 2,4 .venv/bin/python -m experiments.eml_lm_scaling.cached_decode_benchmark
```
