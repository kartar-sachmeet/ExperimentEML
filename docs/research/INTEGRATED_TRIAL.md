# Integrated memory at 1.6M parameters

The gated read helped the model retrieve the byte immediately following a key. Moving punctuation between the key and answer erased that advantage. The conventional Transformer led on short text prediction and Radeon throughput. Keep this as an experimental branch of the model.

## Design

We reused the [local joint training stream](JOINT_LOCAL.md) for 128 FP32 AdamW updates at 0.003. Each update contained four 128-byte text frames, two pairs of retrieval prompts with swapped values, and two addition-modulo-ten prompts. The loss was text cross entropy plus half the mean final-byte loss over six synthetic examples. Each run saw 65,536 text targets, 256 retrieval pairs and 256 arithmetic examples. There was no separate hyperparameter search. The input order matched across arms within each seed.

Each model has four blocks, four heads, width 200 and hidden width 532. The conventional Transformer and pure LogMuP EML each have 1,599,984 parameters. [The integrated model](../../experiments/eml_lm_scaling/integrated_trial.py) starts from identical EML weights and adds a learned scalar gate with 201 parameters. After block two, the current byte addresses earlier bytes by cosine similarity of their embeddings. The read retrieves centered hidden states one position after those bytes, with a logarithmic recency penalty and a null option. A sigmoid gate adds the result to the residual stream before blocks three and four. There is no access to future positions or labels.

This design deliberately builds in the successor relation. The query uses the current byte alone. It adds a dense quadratic attention pass with conventional tensor operations. Training steps and examples match, computational work differs. This run does not use the previous external reader or demonstrate million-byte inference.

## Quality

All checkpoints were scored on CPU. Text loss is in nats per byte on the same 8,192 test targets, lower is better. Recall requires both answers after swapping two digits. The paired tests use 100 prompt pairs at 128 bytes and 20 at 512 bytes. The addition column counts correct responses to 100 samples from held-out operand combinations. The 40 prose pairs use multi-letter names in a sentence with a supplied answer stem.

| Device / seed | Model | Text loss | 128 / 100 | 512 / 20 | Addition / 100 | Prose / 40 | =A7 / 50 | A=7 / 50 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| CPU / 7 | Transformer | 2.9241 | 0 | 0 | 10 | 0 | 0 | 0 |
| CPU / 7 | EML | 3.4175 | 0 | 0 | 9 | 0 | 0 | 0 |
| CPU / 7 | Integrated | 3.3182 | 90 | 20 | 11 | 0 | 44 | 0 |
| CPU / 7 | Read disabled | 3.4682 | 0 | 0 | 11 | 0 | – | – |
| CPU / 31 | Transformer | 2.8729 | 0 | 0 | 9 | 0 | 0 | 0 |
| CPU / 31 | EML | 3.3292 | 0 | 0 | 10 | 0 | 0 | 0 |
| CPU / 31 | Integrated | 3.3048 | 100 | 20 | 9 | 0 | 50 | 0 |
| CPU / 31 | Read disabled | 3.4141 | 0 | 0 | 9 | 0 | – | – |
| Radeon / 7 | Transformer | 2.9793 | 0 | 0 | 10 | 0 | 0 | 0 |
| Radeon / 7 | EML | 3.4175 | 0 | 0 | 9 | 0 | 0 | 0 |
| Radeon / 7 | Integrated | 3.3182 | 90 | 20 | 11 | 0 | 44 | 0 |
| Radeon / 7 | Read disabled | 3.4682 | 0 | 0 | 11 | 0 | – | – |

The format test was added after scoring the first memory checkpoint. Each of 50 fresh pairs preserves the answer position and byte inventory between formats. The only change is moving the equals sign from before each key to after it. The memory input therefore points at punctuation instead of the digit. Disabling memory uses the same trained weights and measures dependence on the path. Separately trained plain EML is the control for the effect of adding the path during training.

## Radeon measurements

| Model | Train seconds | Warm input bytes/s | Peak allocated MiB | Estimated PPT joules |
|---|---:|---:|---:|---:|
| Transformer | 19.64 | 9,411 | 118.9 | 184 |
| EML | 37.25 | 4,651 | 317.4 | 363 |
| Integrated | 37.93 | 4,527 | 323.0 | 364 |

One sequential Radeon replay of seed 7 ran in the order integrated, Transformer, EML. The two CPU seeds trained concurrently on an i9-9980HK, so elapsed times include contention. Timings cover training and transfers with device synchronization at boundaries. Warm throughput excludes the first eight updates. Allocation is the PyTorch peak. Power estimates integrate samples from the local AMD PPT sensor once per update with boundary readings. Readings were coarse, typically 9–10 W under load. They include background GPU activity and omit the rest of the system. The small difference between EML variants is inconclusive. These measurements cannot establish custom silicon efficiency.

## Reproduction

Use the pinned corpus from the joint run, a CPU PyTorch environment, and a ROCm PyTorch interpreter in GPU_PY. Set PPT_PATH to the Radeon hwmon power1_average file in microwatts. The ROCm PyTorch device selector is cuda. Training replaces the corresponding ignored integrated checkpoints. Each score file includes raw counts, input hashes and checkpoint SHA-256. See [recorded results](integrated_results.jsonl).

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
pkg=experiments.eml_lm_scaling
out=$(mktemp -d)
for run in 'cpu 7' 'cpu 31' 'cuda 7'; do
    read -r device seed <<< "$run"
    for arm in memory transformer eml; do
        args=("$device" "$seed" "$arm")
        if [[ $device == cuda ]]; then
            "$GPU_PY" -m "$pkg.integrated_trial" "${args[@]}" --power-path "$PPT_PATH"
        else
            .venv/bin/python -m "$pkg.integrated_trial" "${args[@]}"
        fi
        file="$out/$device$seed$arm"
        .venv/bin/python -m "$pkg.integrated_eval" "${args[@]}" > "$file.json"
        .venv/bin/python -m "$pkg.integrated_transfer" "${args[@]}" > "$file.transfer"
    done
done
.venv/bin/python -m "$pkg.integrated_eval" "$out" > "$out/results.jsonl"
```
