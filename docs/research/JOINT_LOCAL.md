# Local comparison of byte prediction and retrieval

**Decision.** Keep the paired hybrid as an experimental candidate. The large models failed to retrieve swapped values even when both facts fit inside the training window. Before scaling training, establish short-range retrieval across unfamiliar formats, then extend the context. Preserve a text-only Transformer baseline.

## Results on the same saved checkpoints

Test loss in nats per byte, lower is better. These are means over two seeds. Training times give mean CPU seconds in the same order as the two sizes.

| Training | Model | 399,988 parameters | 1,599,984 parameters | CPU seconds |
| --- | --- | ---: | ---: | ---: |
| Joint | Transformer | 2.7675 | 2.8985 | 22 / 78 |
| Joint | Full EML | 3.5194 | 3.3733 | 74 / 178 |
| Joint | Conventional readout | 3.0178 | 2.8822 | 73 / 180 |
| Joint | Conventional readout + mixed attention | 3.0281 | 2.8814 | 72 / 179 |
| Joint | Above + adjacent bytes | 2.9878 | 2.7788 | 73 / 179 |
| Text only | Transformer | 2.5594 | 2.6955 | 15 / 38 |
| Text only | Conventional readout | 2.9295 | 2.7875 | 30 / 82 |
| Text only | Conventional readout + mixed attention | 2.9300 | 2.7853 | 30 / 82 |

The paired hybrid beat the joint Transformer on text at 1.6M for both seeds. At 400K the joint Transformer won. With text alone, the Transformer won at both sizes. There was no paired-embedding text-only arm. The results do not establish general scaling superiority.

**None of the 32 checkpoints answered both sides of a single retrieval pair correctly**, including at 128 bytes and on the prose test. Held-out arithmetic accuracy for joint models ranged from 2.5% to 11% across configurations averaged over seeds. The paired hybrid at 1.6M scored just 2.5%. The models were trained for a short horizon and did not demonstrate these skills. The long-context sample is deliberately small because failure already occurs at short distance.

[Per-run results, timing and data hashes](../../experiments/eml_lm_scaling/joint_eval.json)

## Local Radeon replay

A separate FP32 run on AMD gfx1012 with ROCm PyTorch used the same 1.6M model definitions, seed 7, ordered joint batches and test bytes. The training and test input hashes matched the CPU runs. Time covers 128 synchronized training updates including input transfers. Model setup and CPU scoring are excluded. One run per arm, no hardware power measurements. The framework and underlying numerical kernels differ from CPU. In particular the Transformer reached 2.9241 on CPU and 2.9793 on GPU for this seed.

| Joint model | GPU training seconds | Test nats/byte |
| --- | ---: | ---: |
| Transformer | 17.29 | 2.9793 |
| Full EML | 34.83 | 3.4175 |
| Mixed hybrid + adjacent bytes | 37.42 | 2.7696 |
| Same model with retrieval first | 37.02 | 2.7940 |

We tested a short staged schedule on the GPU by moving text and arithmetic into the last 80 updates. Both arms processed the same ordered examples within each task. Batching and the relative loss weights over time changed. Neither answered both sides of any of 100 short pairs. Neither changed a single top prediction when the values were swapped. The larger run had only 256 training pairs and 48 initial retrieval-only updates. The smaller pilot used 3,000 pairs and 200 initial retrieval-only updates. The tests therefore cannot isolate a model size effect.

[Device runs](../../experiments/eml_lm_scaling/joint_device.jsonl) · [Staged comparison](../../experiments/eml_lm_scaling/joint_stage_device.json)

## How we tested the combined model

We trained 32 CPU checkpoints across two sizes, eight configurations and seeds 7 and 31. Every checkpoint was scored on text, synthetic retrieval, prose bindings and single-digit arithmetic. The mixed model uses EML blocks, a conventional output layer and alternating heads with and without a distance penalty. All heads remain causal. The paired variant also exposes the previous byte on half of the embedding channels. This preserves the parameter count and sequence length. Cached generation for that variant now reads the previous byte before embedding each new one.

The [training runner](../../experiments/eml_lm_scaling/joint_local.py) uses the pinned corpus in its original byte order after shuffling the frames once with seed 73. The two model seeds vary initialization and auxiliary examples. The same language frames are reused across seeds. The subset contains substantial code and template material. This is a small local benchmark with limited relevance to conversational quality.

* Each run takes 128 AdamW updates at 0.003 with a gradient norm limit of 1. Each step predicts 4 × 128 ordinary bytes, giving 65,536 language targets. Validation and test each use 8,192 separate byte targets. The same learning rate was used for all models without a sweep.
* Joint training adds two swapped pairs and two sums per update. Only the last position of each of those six sequences receives loss. The objective adds half the mean of those six cross-entropies to mean language cross-entropy. Language-only controls receive the same ordinary bytes and updates with less total compute. The training hash includes the generated auxiliary examples even for controls that skip them.
* The [evaluator](../../experiments/eml_lm_scaling/joint_eval.py) restores each model from its weights and configuration. It validates checkpoint hashes during aggregation. Counts cover 100, 20 and 5 synthetic pairs per seed at 128, 512 and 2,048 bytes, split evenly across five positions. Each pair trades the target digit with a distractor. The model must answer both correctly. Forty additional prose pairs test the first digit in a supplied answer stem. Addition modulo ten uses 100 prompts drawn with replacement from 20 held-out ordered operands. Uniform guessing over digits would average 10% on addition.
* Timing uses process CPU seconds per run on one thread under shared load. Model construction and evaluation are excluded. Mixed loading, CPU frequency and library differences limit timing comparisons. These are local software measurements. No chip-level energy measurement was made.

## Why the earlier retrieval result changed

We separately reran the 37,456-parameter, one-block pilot with three initializations. Each example in the original task presents five uppercase keys with adjacent digits in lowercase filler. The model sees overlapping byte pairs. Its retrieval readout is the last row of the causal language model, with exactly the same weights. A parity test compares that row with a full forward pass.

| Schedule | Text loss, nats/byte | 2,048-byte pairs correct for seeds 42 / 43 / 44 |
| --- | ---: | --- |
| Text only | 2.7240 | 0 / 0 / 0 |
| Retrieval only | 7.6874 | 120 / 120 / 120 |
| Joint at every step | 2.7629 | 0 / 0 / 120 |
| Interleaved | 2.8194 | 0 / 120 / 120 |
| Retrieval first | 2.5593 | 120 / 120 / 118 |

Every schedule uses 500 optimizer updates. Schedules with retrieval use 3,000 training pairs at 128 bytes. Schedules with text use the same 500 frames, totaling 64,000 language targets. Losses are means for each active task added together. This pilot uses AdamW at 0.012 and omits arithmetic. Its results cannot be used as a size comparison with the larger models.

**Training order helped in this pilot.** The staged run starts with 200 retrieval-only updates and continues with 300 joint updates. The interleaved control distributes exactly the same number of updates with zero, one and two language frames throughout training. Both replay the same retrieval pairs in the same order. Staging reduced text loss for every seed and retained 358 of 360 paired decisions at 2,048 bytes. The seeds share the same evaluation pairs.

**The remaining weakness is format sensitivity.** We replayed staged seed 42 and reproduced its scores. On fresh pairs, the model got 100/100 at each of 128, 512 and 2,048 bytes with adjacent key and value. Writing `A=7` instead of `A7` dropped every score to 0/100. The extra symbol replaces filler, preserving length and key positions. The character is unfamiliar in the retrieval examples and breaks adjacency. The experiment does not separate these two effects.

[Schedule results](../../experiments/eml_lm_scaling/joint_bridge.jsonl) · [Fresh format test](../../experiments/eml_lm_scaling/joint_transfer.json)

## Reproduction

Run from the repository root with the project environment. For the last two commands activate a ROCm PyTorch environment. Each CPU arm runs two seeds at both sizes. Jobs can run in parallel with one thread each. The main CPU checkpoints and individual evaluations stay in the ignored `local_runs` directory. The aggregate files record the data hashes and the original checkpoint file hashes. Re-running training overwrites the corresponding local weights.

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for arm in transformer eml hybrid mixed mixed_pair hybrid_lm mixed_lm transformer_lm; do
    python -m experiments.eml_lm_scaling.joint_local "$arm"
done
python -m experiments.eml_lm_scaling.joint_eval experiments/eml_lm_scaling/local_runs/s[23]_*.pt
python -m experiments.eml_lm_scaling.joint_eval
for task in lm recall joint interleaved staged; do
    python -m experiments.eml_lm_scaling.joint_bridge "$task"
done
python -m experiments.eml_lm_scaling.joint_transfer
python -m experiments.eml_lm_scaling.joint_device
python -m experiments.eml_lm_scaling.joint_stage_device
```
