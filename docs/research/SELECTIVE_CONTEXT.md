# What one million bytes buys us

The original seed-42 pilot scored 5/5 with a distinctive marker in lowercase filler. An independent Claude review flagged that shortcut. With ordinary-looking competitors, the frozen model fails even when we search the entire prefix. Improving which facts the model scores highly is the priority.

These are local CPU experiments with a one-block, 37,456-parameter byte model (LocalLM, span 8). We evaluate the final query byte after chunked prefix encoding. This measures synthetic lookup at up to 1,048,576 bytes. It does not establish million-token language understanding, long-sequence training, generation throughput or hardware efficiency. The FP32 key and value cache alone costs about 384 MiB at that length. No production defaults changed.

## A. Can the model pick the right value?

Each document contains six random digit assignments for A through F. Swap the digits in three pairs, then query each key separately on both versions. Both answers must be correct to earn a point. Three document pairs per condition × six keys × three checkpoints give 54 decisions. Seeds reuse documents and keys share prefixes, so the counts are correlated. The [raw rows](context_results/) include document hashes and per-seed scores.

| Bytes | Filler | Dense | Dense at temperature 0.5 | Global top 32 | Target digit in top 32, out of 108 |
|---:|---|---:|---:|---:|---:|
| 32,768 | Plain | 39 | 53 | 52 | 101 |
| 32,768 | Noise | 1 | 8 | 5 | 38 |
| 131,072 | Plain | 28 | 50 | 49 | 94 |
| 131,072 | Noise | 1 | 5 | 5 | 34 |
| 131,072 | Updates | 15 | 23 | 24 | 87 |
| 1,048,576 | Plain | 9 | 47 | 49 | 97 |
| 1,048,576 | Noise | 0 | 0 | 0 | 11 |
| 1,048,576 | Updates | 7 | 19 | 19 | 94 |

Plain uses lowercase filler and a fixed assignment format. Noise adds uppercase letters excluding A–F, digits, punctuation, three formats and G/H decoys every 256 bytes on average at long lengths. Updates use mixed formats and an older assignment per key in lowercase filler. The latest value wins. On the swapped side an older digit can coincide with the new answer. Positions vary across repetitions.

The noisy test changes multiple factors. In a separate 32,768-byte sweep with lowercase filler and mixed formats, top-32 scores were 51, 52, 50, 51 and 41 for 0, 8, 32, 128 and 512 decoys respectively. Positions also vary across counts. Decoy count alone looks insufficient to explain the collapse. The update results show that even when the right digit reaches the shortlist, the model can still choose poorly.

The benchmark computes a full global score row before selecting 32 entries. An optional streaming implementation bounds score workspace while still scanning all keys. Limiting the other head to the last 2,048 positions preserved aggregate paired scores across the sweep. On 8,192 short SimpleStories development targets, mean bits per byte were 3.523 dense and 3.525 top-32. Lower is better.

### Did short rehearsal fix it?

After 250 local optimizer steps on paired 256-byte prompts, three quarters with noise, fresh 32,768-byte top-32 scores moved from 52 to 54 plain, 1 to 7 noisy and 15 to 19 updates, each out of 54. A separate noisy million-byte document pair shared across seeds moved from 0 to 1 out of 18. Mean short-text loss worsened from 3.525 to 3.854 bits per byte. Keep the original checkpoints. The next experiment should mix prose with progressively longer competing facts and explicit latest-value supervision. Track target inclusion, final paired answers and prose loss separately on fresh documents before scaling up.

## B. Can an index save work?

For seed 42, repetition zero, the exact tree matched all 108 exhaustive top-32 predictions with zero measured logit difference across three lengths and three conditions. The following measurements cover the plain million-byte pair. Each median covers 12 warm queries with the recent head limited to 2,048 positions. Setup covers both prefixes and excludes their shared 11.68 seconds of encoding. Concurrent CPU work makes these exploratory timings.

| Route | Median ms | Setup seconds | Top-32 overlap |
|---|---:|---:|---:|
| Scan | 32.5 | 0 | 100% |
| Exact tree | 40.3 | 34.00 | 100% |
| Fixed four bytes | 9.2 | 0.95 | 69% |
| Fixed six bytes | 7.6 | 0.94 | 60% |
| Dynamic | 12.3 | 1.77 | 73% |

The tree checked about 29,060 individual prefix keys plus 83,880 block summaries per query and added about 277 MiB of index arrays per prefix. All routes retained the original cache. Patch routes score one representative per patch, then rescore bytes around the best 128 patches. Faster warm queries come with lost candidates. None solved noisy million-byte recall.

## C. Should patches be dynamic?

A [separate four-seed MLP experiment](../../experiments/eml_lm_scaling/byte_patches_metrics.json) compared fixed six-byte groups with causal boundaries fitted on training byte transitions. Dynamic patches averaged 5.67 bytes on held-out text and improved mean loss from 4.0134 to 4.0061 bits per byte, winning three seeds. They also required about 14% more padded slots. This small gain does not establish an end-to-end speedup.

## Reproduce

Follow [Teaching transfer](TEACHING_TRANSFER.md) through the continue checkpoints, retaining the same shell variable d for the SimpleStories directory. Run from the repository root with the pinned corpus available.

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
pkg=experiments.eml_lm_scaling
out=$(mktemp -d)
for seed in 42 43 44; do
    .venv/bin/python -m "$pkg.context_bench" "$seed" > "$out/$seed.jsonl"
    .venv/bin/python -m "$pkg.context_adapt" "$seed" > "$out/adapt$seed.json"
    .venv/bin/python -m "$pkg.context_confirm" "$seed" "$d/simple.json" > "$out/confirm$seed.json"
done
.venv/bin/python -m "$pkg.context_short" "$d/simple.json" > "$out/short.json"
.venv/bin/python -m "$pkg.context_routes" > "$out/routes.jsonl"
.venv/bin/python -m "$pkg.byte_patches_benchmark" > "$out/byte_patches_metrics.json"
```
