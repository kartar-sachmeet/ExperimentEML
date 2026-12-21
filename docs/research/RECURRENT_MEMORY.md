# Recurrent retrieval and EML readout

The [earlier four-layer model](PARALLEL_MEMORY.md) failed all complete two- and three-step pairs. A new recurrent reader solved the original shuffled chains and generalized to five steps in a structured grammar. Its input representation, scoring and training differ from the earlier model. This experiment establishes that a small reader can follow these links. It does not show the language model can reason over prose.

## A. Multi-byte keys and values

The [reader](../../experiments/eml_lm_scaling/recurrent_memory.py) uses frozen byte embeddings from the four-layer, 166,017-parameter checkpoint. It groups consecutive ASCII letters and digits into a single token and treats punctuation separately. It accepts at most ten bytes per token. The query is supplied separately. Token order within a name is retained by concatenating padded byte embeddings. A learned network scores candidate roles using each token and three preceding tokens. Each candidate can refer to one of the four previous tokens. The reader sees the full visible document, without gold record boundaries or a parsed graph.

This is a separate 12,533-parameter reader. It copies from the input. The LM's hidden layers and output projection are not invoked during these graph queries. Stage A used 240 AdamW updates of five paired one-step examples with word keys and digit values. The test with shared prefixes and suffixes scored 83/100 using whole names versus 16/100 using only the last byte.

## D. Recurrence and stopping

The reader indexes the document once. It predicts either a token or a learned stop option. Each predicted token becomes the next query. Training uses a differentiable weighted average of candidate vectors, with a loss for each correct value and a final stop. Inference can use the winning token or soft feedback. The [evaluation](../../experiments/eml_lm_scaling/recurrent_eval.py) never passes the true length to the free-running decoder. It checks the first stop within seven decisions. The callable follow method exits on stop, cycle or budget exhaustion.

Stage D continued A for 240 updates, three quarters on two-step paths and the rest on one-step paths. Stage C subsequently mixed letters, generated names, alphanumeric codes and digits for another 240 updates. An equal-budget branch continued D with the previous distribution. Each score below counts both swapped versions correct at every step, including stopping. Two seeds reuse 50 document pairs each, so 100 decisions are correlated. The training and evaluation sets use different random seeds.

| Reader with feedback | Original 3 steps | Word keys, 5 steps | Mixed, 5 steps | Similar keys | Competing digit |
|---|---:|---:|---:|---:|---:|
| A, one-step training | 100 | 100 | 80 | 83 | 48 |
| D, recurrent training | 100 | 100 | 98 | 71 | 37 |
| C, varied values | 100 | 100 | 98 | 81 | 27 |
| Equal extra training without C | 100 | 100 | 98 | 94 | 47 |

Keeping the original query fixed scored zero on five-step word paths. Repeatedly applying the one-step model already solved them. The specific improvement from D on mixed chains came from stopping. Ignoring the stop decision and supplying the correct length produced 100/100 for both A and D. C gave no extra improvement on mixed five-step chains.

In a [separate check](../../experiments/eml_lm_scaling/recurrent_stress.py), each document contained paths of lengths one, three and five. All nodes were five-letter lowercase identifiers. The terminal labels rotated across chains while the input inventory stayed fixed. C scored 100/100 at each length, plus 100/100 missing-key refusals. A simple parser that splits clauses on semicolons and follows the first and last token also solves these clean graphs. The tests do not establish a benefit over a parser when the grammar is known.

## E. Full-width EML output

The original grouped projection connects each output to half the input channels with two learned log weights per connection. The [new projection](../../experiments/eml_lm_scaling/readout_recovery.py) uses one signed parameter per connection and connects every channel. It starts at the grouped projection's function. With squashed activation z and clamped parameter w, each contribution before bias is

    (exp(w+z) - exp(w-z) - exp(-w+z) + exp(-w-z)) / 8

The software factors this sum using a matrix multiplication. The rest of the joint model still uses conventional operations including its memory gate. No multiplier-free hardware, fixed-point safety or throughput advantage is claimed.

Each architecture trained from scratch on the same joint batches per seed for 192 updates. The body rate stayed at 0.008. Each output used rates 0.008, 0.032 and 0.08. We chose the lowest loss on 4,096 validation bytes independently per seed and readout, then measured loss on the same 8,192 test bytes. Seeds 42 and 44 were added after inspecting 7 and 31. All models had 166,017 parameters. Lower nats per byte is better.

| Seed | Dense | Grouped EML | Full-width EML |
|---|---:|---:|---:|
| 7 | 2.9654 | 3.0178 | 2.8889 |
| 31 | 2.9318 | 2.9734 | 2.9428 |
| 42 | 2.9943 | 3.0403 | 3.0150 |
| 44 | 2.9426 | 2.9788 | 2.9353 |
| Mean | 2.9585 | 3.0026 | 2.9455 |

Full-width beat grouped in all four seeds and dense in two. The small mean advantage over dense depends heavily on seed 7.

## Combined replay and remaining failures

We [retrained A, D and C](../../experiments/eml_lm_scaling/recovery_eval.py) on the selected full-width model's frozen embeddings. Across four seeds, the reader scored 200/200 on original three-step pairs, 196/200 on five-step mixed pairs, 44/200 on competing digits and 0/200 on the unseen relation “is assigned to”. This tests compatibility of the embeddings. The projection itself does not generate the copied answers.

A [follow-up](../../experiments/eml_lm_scaling/recurrent_followup.py) compared 180 additional varied-relation updates against 180 ordinary updates for seeds 7 and 31. Longer relations and extra digits raised the competing-digit score from 31 to 96 and the previously failed long relation from 0 to 100 out of 100. Similar-name accuracy dropped from 97 to 60. Fresh five-step combinations scored 77/100 with diverse training versus 0/100 for the ordinary continuation. These tests were designed after inspecting earlier failures.

On another 100 fresh pairs per seed, increasing the cosine score scale from 32 to 128 at inference improved similar-name matches from 112/200 to 200/200. On fresh five-step combinations it moved 149/200 to 150/200, with individual runs scoring 95 and 55. Hard selection and soft feedback differed on this test. More reliable selection among competing facts is the next open problem.

## Reproduce locally

The [raw records](recurrent_results.jsonl) include per-seed metrics, training hashes, controls and all 36 readout runs. Use the pinned corpus and the two small output joint checkpoints from [the previous pilot](PARALLEL_MEMORY.md). Commands replace the corresponding ignored research weights. Test prompts are synthetic and language results use the existing project test split.

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
pkg=experiments.eml_lm_scaling
out=$(mktemp -d)
for seed in 7 31; do
    for stage in A D C control; do
        .venv/bin/python -m "$pkg.recurrent_memory" "$seed" "$stage"
    done
    .venv/bin/python -m "$pkg.recurrent_eval" "$seed" A D C control
done
for seed in 7 31 42 44; do
    for kind in dense grouped full; do
        .venv/bin/python -m "$pkg.readout_recovery" "$seed" "$kind" > "$out/E$seed$kind.log"
    done
    .venv/bin/python -m "$pkg.recovery_eval" "$out" "$seed"
done
.venv/bin/python -m "$pkg.recurrent_stress"
for seed in 7 31; do
    .venv/bin/python -m "$pkg.recurrent_followup" "$seed"
done
```
