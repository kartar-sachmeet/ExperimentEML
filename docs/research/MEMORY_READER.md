# Can a small reader learn which facts to copy?

The [previous experiment](SELECTIVE_CONTEXT.md) lost most relevant digits among noisy candidates. This experiment gives the system a literal search operation and trains a separate reader. The reader transferred to unfamiliar wording within the same assignment pattern. A hand-written parser still matched or beat it. Keep this as an opt-in research experiment.

## What is learned

For a query ending in `?A`, the [reader](../../experiments/eml_lm_scaling/memory_reader.py) scans for occurrences of the final byte in the visible history, excluding the two query bytes. A 6,263-parameter network uses a gate on the suffix, a GRU that selects a byte in the next 12 positions or rejects the mention, and a learned scalar penalizing earlier records when later records look valid. The recency formula, literal search and copying are built in. Search still reads the history on every request. Its memory use depends on the number of hits.

The LM stays frozen. The reader has no access to its hidden states. A successful read bypasses the LM, and a refusal can fall back to the LM. We score refusals as failures on positive retrieval tests. The missing-record test measures reader abstention alone. The LM can still guess after a fallback.

Each CPU run used 450 AdamW updates with 12 synthetic prompts per step and one SimpleStories training frame as negative examples for both the gate and pointer. Training length grew from 512 to 2,048 to 8,192 bytes in equal stages. Every training prompt had eight occurrences of its key. Since the reader only sees local windows, increasing filler length alone adds little difficulty.

The first reader saw six fixed separators. After inspecting its errors, we diversified valid and invalid examples and masked the key identity in the query gate. These changes were tested together. The new word templates and random document seeds in the fresh test were reserved for the second comparison. None of its three separators appeared in the generated positive training records across the three seeds.

## Results at 1,048,576 bytes

| Test | First reader | Revised reader | Revised without recency | Last mention then first digit | Six known formats | Broader parser |
|---|---:|---:|---:|---:|---:|---:|
| Original noise | 54/54 | 54/54 | 54/54 | 54/54 | 54/54 | 54/54 |
| Original updates | 54/54 | 54/54 | 26/54 | 54/54 | 54/54 | 54/54 |
| Misleading mentions before latest fact | 180/180 | 180/180 | 90/180 | 180/180 | 180/180 | 180/180 |
| Misleading mentions also after | 60/180 | 177/180 | 89/180 | 0/180 | 180/180 | 180/180 |
| New query letters | 60/180 | 170/180 | 89/180 | 0/180 | 180/180 | 180/180 |
| Unseen formats | 27/180 | 177/180 | 130/180 | 0/180 | 0/180 | 180/180 |
| Fresh wording and decoys | 0/180 | 180/180 | 90/180 | 0/180 | 0/180 | 180/180 |

Each point requires both answers after swapping the latest digits. The original tests use three document pairs, the new ones ten, each with six keys shared across three training seeds. These decisions are correlated. Deterministic controls reuse the same documents across seeds. The original noise test excludes queried letters from filler, which explains why literal search does so well. The harder million-byte prompts have 128 mentions per key including two valid assignments. The broad parser was designed with knowledge of the task and excludes the misleading word “in”. It is an engineering control.

On 180 queries without an answer the revised reader made **5 false copies**, down from 120. The broad parser made zero. On 8,192 short SimpleStories development targets per seed the revised gate activated ten times per seed and copied zero times. Mean top-32 loss stayed at 3.525 bits per byte. This checks interference on short prose only.

## A limitation we can prove

Compare `ignore A=3 … accept A=8` with `accept A=3 … ignore A=8`. With enough spacing both inputs yield identical windows. Every reader returned 8 for both. No amount of additional training with this input representation can solve both cases. The next design needs evidence from before the key and examples where the latest mention is invalid. Test paired changes to scope, multi-byte names and values, and ordinary prose containing real facts before spending on larger training.

## Reproduce

Use the checkpoints and SimpleStories file from [Selective context](SELECTIVE_CONTEXT.md). The [evaluation code](../../experiments/eml_lm_scaling/memory_eval.py) records per-seed counts, exact positions, refusals and prose scores in [these results](reader_results/). Files without a prefix are the first reader.

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
pkg=experiments.eml_lm_scaling
out=$(mktemp -d)
for variant in '' wide; do
    for seed in 42 43 44; do
        .venv/bin/python -m "$pkg.memory_reader" "$d/simple.json" "$seed" "$variant"
        .venv/bin/python -m "$pkg.memory_eval" "$d/simple.json" "$seed" "$variant" > "$out/$variant$seed.jsonl"
    done
done
```
