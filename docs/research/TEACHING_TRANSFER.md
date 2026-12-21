# Teaching memory and reasoning to EML-LM

**Decision.** Invest the next local training budget in recognizing the same relationship across different wording, distractors and query forms. Keep a text-only control. The small model can carry a short binding across 2,048 bytes of filler, yet moving the key away from its value by nine bytes or asking a sentence question often defeats it. There is little evidence that a longer context setting alone would help.

This study follows the [earlier 400K and 1.6M comparison](JOINT_LOCAL.md). The new experiments are separate CPU pilots with 37,456 parameters for memory and 35,408 for chain tracing. The 100M assistant is unchanged. [Per-seed measurements](transfer_runs.json) and [source audit](source_fit.json) are included. Training examples were generated locally or came from the SimpleStories sample described below.

## Which data to use

| Priority | Source | Use and boundary |
| --- | --- | --- |
| Now | Original [memory](../../experiments/eml_lm_scaling/transfer_memory.py), [language](../../experiments/eml_lm_scaling/transfer_language.py) and [chain](../../experiments/eml_lm_scaling/chain_data.py) generators under the [repository MIT license](../../LICENSE) | Generate paired interventions, verified edges and intermediate targets on demand. Keep every rendered version of a problem in the same split. |
| Now | [SimpleStories](https://huggingface.co/datasets/SimpleStories/SimpleStories), MIT data card | Use story text for language replay, then write questions about independently verified facts. Preserve generation IDs before windowing. The [paper](https://arxiv.org/abs/2504.09184) describes controllable generation. This pilot trained on plain story text alongside separate synthetic questions. |
| Next | [Reasoning Gym](https://github.com/open-thought/reasoning-gym) and [DeepMind Mathematics](https://github.com/google-deepmind/mathematics_dataset), Apache-2.0 code | Start with bounded integers, comparisons, lists and variable tracking. Check individual assets and independently recompute labels. Track effective generator seeds. Confirm rights separately for downloaded archives. |
| At 512–1,024 training bytes | [OpenAI GSM8K](https://huggingface.co/datasets/openai/gsm8k), [MIT](https://github.com/openai/grade-school-math/blob/master/LICENSE), and [DeepMind AQuA-RAT](https://github.com/google-deepmind/AQuA), [Apache-2.0 repository](https://github.com/google-deepmind/AQuA/blob/master/LICENSE) | Deduplicate by underlying question before selecting variants. Use a verified numeric target or a checked derivation. Randomize choice order and remap the answer. Keep official tests sealed. |
| Later | [PrOntoQA](https://github.com/asaparov/prontoqa) and [RuleTaker](https://github.com/allenai/ruletaker), Apache-2.0 repositories | Generate fresh fictional relations with uniquely derivable answers. Vary proof depth separately from vocabulary. Distinguish false statements from unknown ones. Check external dependencies and any external data grants. |
| Evaluation only | [OpenAI MRCR](https://huggingface.co/datasets/openai/mrcr) and [LongMemEval cleaned](https://huggingface.co/datasets/xiaowu0162/longmemeval-cleaned), MIT cards | Use for repeated requests, time, corrections and abstention once inputs fit. Retain a separate small analogue. Review upstream chat rights and privacy before reuse. |

[Memory source review](MEMORY_SOURCES.md) and [reasoning source review](REASONING_SOURCES.md) distinguish dataset terms from generator terms and cover alternative licenses. TinyStories is CDLA-Sharing-1.0, despite the similarity of its name to SimpleStories. A mixed collection can have different terms per component, as the [SmolTalk card](https://huggingface.co/datasets/HuggingFaceTB/smoltalk#license) explains. Before redistribution retain applicable copyright, license, modification and notice information. Third-party rows and checkpoints are excluded from the commit.

### What actually fits

We downloaded and hashed both original **training** files and measured every UTF-8 record using [this serializer](../../experiments/eml_lm_scaling/source_fit.py). Counts are for complete question and solution with delimiters and final newline. AQuA includes all options and the correct letter. One extra byte is allowed as the final next-byte target. No record was trimmed.

| Source | Rows | Median complete bytes | Fits 128 | Fits 512 | Fits 1,024 |
| --- | ---: | ---: | ---: | ---: | ---: |
| GSM8K | 7,473 | 492 | 0 | 4,039 | 7,283 |
| AQuA | 97,467 | 366 | 1,442 | 74,677 | 95,675 |

Even omitting derivations, only 415 GSM8K and 16,820 AQuA rows fit 128. AQuA has 80,924 distinct question strings. Repeated questions may differ in choices or solutions. A short-only filter changes the task distribution. Keep length buckets, preserve derivations, and evaluate full questions before buying more compute.

## What changed the result

### Give attention a usable local representation

The earlier input encoded the previous byte beside the current byte. When the model sees the digit in `A=7`, the previous byte is `=`. The key is still elsewhere in the sequence, but a single block has no earlier attention block to combine it with the value. We changed the previous-byte channels to a normalized sum of the preceding eight embeddings. This keeps the number of parameters fixed and loses order within that sum. It is a software experiment with extra aggregation cost.

Inspired by [associative recall studies](https://arxiv.org/abs/2312.04927) and [research on diversity during training](https://arxiv.org/abs/2309.14316), we crossed span and separator diversity. Every model had 500 updates, six swap pairs per update, 128-byte training inputs, the same mixed attention, 256 possible output bytes and the same learning rate. For each prompt, two assignments trade values. Both answers must be right. Diversity uses adjacency, equals, colon, “is” and an arrow. The staged variant uses 200 adjacent-only updates then 300 varied updates. All three initializations share evaluation rows. These are decisions across seeds, not independent new examples per seed.

| Memory training | Adjacent /300 | Equals /300 | Unseen ` := ` /300 | Unseen “has” /300 | 2,048 bytes with ` := ` /75 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Previous byte, adjacent | 300 | 0 | 0 | 0 | 0 |
| Previous byte, varied | 1 | 0 | 1 | 1 | 0 |
| Eight bytes, adjacent | 298 | 210 | 101 | 168 | 25 |
| Eight bytes, varied | 239 | 239 | 235 | 225 | 51 |
| Eight bytes, staged | 294 | 291 | 270 | 249 | 67 |

The advantage depends on the local representation. A gap of nine separator bytes gave only 1/300 for the staged model. Densely grouped bindings gave 106/300. In the long test only five facts occur among random lowercase filler. That is an easier task than reading a document of the same size.

### Keep testing language and recall together

[SimpleStories English](https://huggingface.co/datasets/SimpleStories/SimpleStories/tree/e63b8adc3b1a1bdc7cac5b500d150b71346b0628) was sampled through the rows API. We pinned the ordered story content by hash. The first 100 train stories had distinct generation IDs. We took 500 nonoverlapping 129-byte frames from the first 80 stories and 64 frames from the other 20. No identical frame crossed the split. This is an exploratory development sample from the training partition, not an official test. Its distribution is different from the earlier repository corpus.

| Schedule | Prose loss in nats/byte ↓ | Unseen separator /300 | “has” /300 | Long /75 |
| --- | ---: | ---: | ---: | ---: |
| Prose only | 2.214 | 0 | 0 | 0 |
| Add prose after 200 simple retrieval updates | 2.270 | 123 | 131 | 24 |
| Complete staged memory first, then continue with prose and retrieval | 2.442 | 298 | 271 | 74 |

All arms have 300 updates with the same prose frames. The last arm uses 800 total updates, resets AdamW, reduces learning rate from 0.012 to 0.003 and changes retrieval seed at the transition. It preserves more recall while increasing prose loss by 10.3% over prose alone. This comparison cannot isolate order from learning rate or extra practice.

**New formats exposed the limit.** The last checkpoint family scored 205/300 on fresh short labels, 66/300 on sentence facts, 10/300 with a natural question, 3/300 with unseen key letters and 38/300 on corrections. On missing keys it emitted a digit 283 times in 600 prompts and never emitted the designated unknown byte. It had no abstention training. These stress tests vary more than one feature and are diagnostic.

We then ran a matched 300-update extension. Both branches replayed the same prose and number of synthetic pairs. One continued compact notation. The other used varied sentence and question templates in three out of four updates. The [new evaluation](../../experiments/eml_lm_scaling/transfer_language.py) holds out the exact templates and varies sentence wording, with the same key alphabet and one-digit values. Correct pairs rose from 6/300 in the compact control to **43/300** with sentence practice. Prose loss was 2.336 versus 2.380. This is still weak transfer. [COGS](https://arxiv.org/abs/2010.05465) motivates holding out combinations of familiar elements and [the reversal study](https://arxiv.org/abs/2309.12288) motivates training both directions explicitly where valid.

### Teach one verified step at a time

The [chain generator](../../experiments/eml_lm_scaling/chain_data.py) shuffles three disjoint chains and changes two destinations while preserving symbol counts. An independent parser verifies every intermediate node and final answer. For `A>B;B>7;A?` the path target is `B7`. Actual prompts include distractors. The trace model predicts a node, appends its prediction plus a question mark, and queries again. During training the preceding node is supplied. No gold intermediate is supplied at evaluation.

We compared a final-digit target with step targets on the same 1,200 updates of eight pairs. The first 200 updates train one edge, followed by 800 two-edge and 200 additional one-edge updates. Both use the same three-byte local encoder. Step targets require extra predictions and compute. This tests explicit decomposition plus repeated inference. It does not show that a single forward pass learns implicit reasoning.

* On fresh examples with the familiar notation, final-only versus step training scored 11/300 versus 200/300 for two edges and 4/300 versus 198/300 for three edges. The initial evaluator supplies the number of steps. Seeds alone do not guarantee disjoint graphs.
* The [stricter follow-up](../../experiments/eml_lm_scaling/transfer_holdout.py) excludes training graphs regardless of clause order, scores the entire predicted path and stops at the first digit with a five-step cap. The same three-edge graphs scored **0, 100 and 97 out of 100** by seed. With a colon replacing the arrow these became **0, 87 and 17**. Reversing the written relation and changing the query syntax gave **0 for all three**. The training set never contained three-edge chains. Two runs transferred to more steps, one failed, and the notation mattered.

[Scratchpad research](https://arxiv.org/abs/2112.00114) motivates explicit intermediate targets. [OpenAI process supervision](https://arxiv.org/abs/2305.20050) studies scoring individual steps, a distinct intervention. [DeepSeek-R1](https://arxiv.org/abs/2501.12948) and [Qwen2.5-Math](https://arxiv.org/abs/2409.12122) motivate verified feedback and staged improvement. Their systems operate at different scales. Start with cheaply checked supervised paths. Consider reward training only after the model generates enough valid attempts to distinguish good and bad steps.

## Decision for the next run

1. Keep the eight-byte variant as a baseline. Compare a learned local encoder that preserves order and can combine keys with values beyond eight bytes. Use the same stream, parameter budget, updates and evaluation.
2. Generate a fact table first, then render it as lists, sentences, dialogues, corrections and questions. Include unknowns explicitly. Randomize which name gets which value, teach both directions only where unambiguous, and hold out name sets, relations, syntactic forms and larger graphs. Include multi-byte names and values. Keep entire scenarios in a single partition.
3. Start with short verified retrieval and trace tasks. Mix in stories and replay earlier skills. Include a matched continuation control with identical optimizer resets and examples. Compare prose loss and worst-seed paired accuracy from the same checkpoints. Keep the public test sets sealed.
4. Proposed scale gate: at least 90% paired accuracy on every new short format in each of three seeds, at most 5% false answers on missing keys and at most 2% prose loss regression. Recheck with a fresh sealed set. Current pilots fail these criteria. Establish this at small scale before a new 1.6M or 100M run.

## Reproduce locally

Run from the repository root using the project environment. External cache files stay outside Git. The SimpleStories endpoint is mutable. The loader rejects changed content, and the pinned revision above identifies the source. The scripts save model weights under the ignored `local_runs` directory. The holdout and continuation commands depend on earlier runs.

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
d=$(mktemp -d)
pkg=experiments.eml_lm_scaling
.venv/bin/python -m "$pkg.source_fit" "$d" --fetch
curl -fsSL 'https://datasets-server.huggingface.co/rows?dataset=SimpleStories%2FSimpleStories&config=default&split=train&offset=0&length=100' -o "$d/simple.json"
for span in 1 8; do
    for varied in 0 1; do
        .venv/bin/python -m "$pkg.transfer_memory" "$span" "$varied"
    done
done
.venv/bin/python -m "$pkg.transfer_memory" 8 1 200
for mode in prose joint continue; do
    .venv/bin/python -m "$pkg.transfer_prose" "$d/simple.json" "$mode"
done
.venv/bin/python -m "$pkg.transfer_challenge"
for seed in 42 43 44; do
    .venv/bin/python -m "$pkg.transfer_language" "$d/simple.json" "$seed"
done
for trace in 0 1; do
    .venv/bin/python -m "$pkg.transfer_chain" "$trace"
done
.venv/bin/python -m "$pkg.transfer_holdout"
```
