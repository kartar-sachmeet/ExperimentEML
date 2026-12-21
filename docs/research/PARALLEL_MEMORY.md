# Combining variable-offset memory and language training

The combined model recovered the digit when punctuation and short words moved it away from the query key. It still confused competing values and failed to follow a chain of bindings. The strongest language improvement came from a conventional linear output projection. This makes the combined model a hybrid.

## What changed

The [previous trial](INTEGRATED_TRIAL.md) read exactly one byte after a matching key. The [new experiment](../../experiments/eml_lm_scaling/parallel_memory.py) tests three changes.

* **A, context.** Each candidate looks back ten positions for the best embedding match to the current query byte. The candidate value is a contextual hidden state. The query still uses a single byte. This limits the model to a local relationship and leaves dense quadratic attention in place.
* **B, selection.** The selector adds a learned scalar to each candidate score. The simpler version scores the candidate byte embedding. The joint version scores its intermediate hidden state. Both require the span search in A, so these are nested comparisons. There is no supplied digit mask or answer position.
* **D, language.** We substituted one component at a time in the EML model. The dense output and feed-forward projections start with the corresponding EML value and derivative at zero. The other substitutions were layer normalization and conventional scaled dot-product attention.

All CPU runs received 192 updates on 24,576 text targets and 384 swapped retrieval pairs. Every update used two 64-byte text sequences and four synthetic sequences. The loss was text cross entropy plus half the retrieval cross entropy. Each retrieval prompt contains five keys, five distinct digits and lowercase filler. The training separators were adjacency, equals, “is”, “has” and an arrow. Facts were spaced in 12-byte slots. This differs from the previous training distribution and byte budget. Compare arms within this run.

## What helped language?

Four layers, about 166,000 parameters, seed 7. Validation loss in nats per byte over 4,096 targets, lower is better. Each arm received two global learning rates. No separate tuning of component rates was done.

| Single change to EML | 0.003 | 0.008 |
|---|---:|---:|
| None | 3.5714 | 3.1688 |
| Attention | 3.5680 | 3.1427 |
| Normalization | 3.5261 | 3.1155 |
| Feed-forward projections | 3.4343 | 3.9041 |
| Output projection | 3.0602 | 2.9245 |
| Conventional Transformer control | 2.8781 | 3.1916 |

## What helped retrieval?

We chose the lower validation loss per small arm before the transfer comparison. Test loss uses the same 8,192 corpus targets across runs. Each retrieval column counts pairs correct on both versions out of 50. Tests share underlying prompts across model arms. The new wording was “A holds 7”, with the digit eight bytes after the key. The long variant uses 256 bytes. A decoy changes the format to “A3:7” with a wrong digit after the key. The repeat test appends a misleading occurrence such as “Ax9” to a prompt with equals assignments.

| Four layers, seed 7 | Test loss | Mixed | New wording | Long | Decoy | Repeat |
|---|---:|---:|---:|---:|---:|---:|
| Transformer | 2.9580 | 0 | 0 | 0 | 0 | 0 |
| Plain EML | 3.2934 | 0 | 0 | 0 | 0 | 0 |
| Fixed successor | 3.3137 | 2 | 0 | 0 | 0 | 0 |
| Span alone | 3.3166 | 1 | 0 | 1 | 0 | 0 |
| Span and byte selector | 3.3584 | 49 | 50 | 49 | 14 | 6 |
| Span and contextual selector | 3.3075 | 46 | 50 | 49 | 22 | 0 |
| Dense output alone | 2.9749 | 0 | 0 | 0 | 0 | 0 |
| Dense output and byte selector | 2.9692 | 50 | 50 | 50 | 15 | 8 |
| Dense output and contextual selector | 2.9654 | 50 | 50 | 50 | 16 | 3 |

The learned selector mattered. Contextual scoring showed no consistent advantage over scoring the byte directly. The [tests](../../tests/test_parallel_memory.py) also verify that taking the first digit within ten bytes of the last matching letter solves every clean retrieval prompt. These data cannot establish semantic understanding.

### Original scale replication

At 1.6M parameters we fixed seed 7 and the previous rate of 0.003 for all arms. The rank of the Transformer changed across scales. The larger control had no rate sweep and this short trial cannot establish general language superiority.

| Model | Test loss | Mixed | New wording | Long | Decoy | Repeat |
|---|---:|---:|---:|---:|---:|---:|
| Transformer | 3.2477 | 0 | 0 | 0 | 0 | 0 |
| EML with fixed successor | 3.2876 | 1 | 0 | 0 | 0 | 0 |
| Dense output with fixed successor | 2.9109 | 3 | 0 | 0 | 0 | 0 |
| Combined | 2.9607 | 50 | 50 | 50 | 16 | 9 |

The combined model scored 50/50 on each of adjacency and equals. Disabling the read on the same checkpoint reduced all seven paired scores to zero. The dense-output fixed model had the lowest text loss but scored 0/50 on equals.

## C. Depth and reasoning

We kept approximately 166,000 parameters by narrowing deeper networks. Each row averages text loss across seeds 7 and 31 and sums paired successes over the two runs on the same 50 cases. The 100 decisions therefore share inputs. Width, compute and depth change together.

| Layers | Parameters | Text loss | New wording | Decoy | Repeat | Full two-hop paths | Full three-hop paths |
|---|---:|---:|---:|---:|---:|---:|---:|
| 4 | 166,017 | 2.9486 | 100 | 28 | 4 | 0 | 0 |
| 8 | 165,761 | 3.0060 | 100 | 35 | 4 | 0 | 0 |
| 12 | 166,113 | 3.1556 | 100 | 32 | 1 | 0 | 0 |

The [chain evaluation](../../experiments/eml_lm_scaling/parallel_eval.py) externally supplies the number of hops. Only a predicted byte becomes the next query. A pair must have both full paths correct. A lucky final digit does not count. Chains also introduce shuffled, crowded clauses, a wider alphabet and intermediate letters as answers. Failure here cannot isolate reasoning from representation or decoding.

After 96 [extra updates](../../experiments/eml_lm_scaling/parallel_chain.py) on intermediate and final answers from two-hop chains, all depths still scored zero complete two- and three-hop pairs. Four-layer mean text loss worsened to 3.554. [Inserting eight spaces](../../experiments/eml_lm_scaling/parallel_spacing.py) between records raised four-layer one-hop performance after those updates from 27 to 83 out of 100. Complete longer paths stayed at zero. Test record boundaries and letter-valued answers separately before increasing depth.

## Reproduction

Run from the repository root with the pinned local joint corpus. [Raw results](parallel_results.jsonl) include 24 screening rows, 18 full evaluations, six continuation runs and six spacing checks. The nine small four-layer full evaluations reuse screened weights. Each training command replaces its matching ignored local checkpoint. Timings include concurrent CPU activity and are unsuitable for throughput comparisons.

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
pkg=experiments.eml_lm_scaling
run=$(mktemp -d)
.venv/bin/python -m "$pkg.parallel_memory" output joint 7 .008 --depth 4 > "$run/model.json"
.venv/bin/python -m "$pkg.parallel_eval" "$run/model.json" full
.venv/bin/python -m "$pkg.parallel_chain" 7 4
.venv/bin/python -m "$pkg.parallel_spacing" 7 4
```

For the screen use seed 7 with each rate and evaluation mode `dev`. Run `none` memory for each language component, then `fixed`, `context`, `selector` and `joint` for EML and `selector` and `joint` for output. For the original scale append `--large` to training at 0.003 with the four configurations above. For depth use output joint at 0.008 with depths 4, 8 and 12, seeds 7 and 31. Pass the same seed and depth to both follow-ups.
