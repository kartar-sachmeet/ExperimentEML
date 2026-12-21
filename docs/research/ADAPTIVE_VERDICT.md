# Adaptive reasoning verdict

**Reject the broad transfer claim for this model and training budget.** The primary system reliably follows symbolic links beyond the training depth. It fails to transfer that skill to ordinary wording or to count the same links. This is evidence against describing this checkpoint as a general-purpose reasoner. It does not rule out other architectures, training budgets or datasets.

The [protocol](ADAPTIVE_PROTOCOL.md) and deterministic paired test generator were committed in eb4c1ac before training. The primary comparison uses two seeds and one final answer byte. The minimum was 40/50 on every required cell for each seed, plus depth and one-step ablation requirements. Both answers in an edited pair must be right. All generated pairs retain the byte inventory and change the answer. Graphs are disjoint by sorted edge set across training and primary test cells. Seeds share evaluations. Templates, single-letter names and artificial task distributions limit generalization. The ten hand-authored story pairs and later diagnostics were added after the protocol.

## 1 and 2. Integrated recurrence and learned depth

The [model](../../experiments/eml_lm_scaling/adaptive_lm.py) trains all layers from the four-block full-width EML checkpoints. The causal language path and recurrent answer path share the embeddings, contextual backbone and 256-byte vocabulary head. The final-position layer considers a fully visible raw byte prompt. It learns local associations within 32 bytes, repeatedly updates a latent vector, and learns a stop score. It has a strong inductive bias for matching a query at the end of the prompt. The recurrent state starts at the last byte. No external reader, pointer copying at output, graph table, parser, or correct hop count enters prediction. It is a specialized recurrent head inside the model. Ordinary text decoding uses the causal path alone.

The 199,301-parameter primary model received 360 compact updates and 240 mixed language updates on one- and two-step paths. Each update used six prompts and one 128-byte language frame. Answer-only training marginalizes over three possible exit depths. Inference exits when the learned stop logit reaches zero or after six updates. The assisted comparison additionally teaches intermediate answers and exit depth.

| After the language stage | Answer seed 7 | Answer seed 31 | Assisted seed 7 | Assisted seed 31 |
|---|---:|---:|---:|---:|
| Three symbolic links | 50 | 50 | 50 | 35 |
| Five symbolic links | 50 | 50 | 50 | 37 |
| Familiar prose, two transfers | 1 | 5 | 1 | 0 |
| New active wording, three transfers | 1 | 3 | 0 | 2 |
| Reversed wording, three transfers | 0 | 0 | 0 | 0 |
| Count transfers, zero-shot | 0 | 0 | 0 | 0 |

All rows use 50 pairs per seed. Counting changes the requested operation and uses a digit absent from the prompt. This is a hard zero-shot check. Familiar prose independently fails the criterion. The grammar oracle scored 50 on all primary cells. The primary causal path scored 2.6985 and 2.7187 nats per byte on 8,192 test targets.

* Both primary runs selected the correct depth on all 100 individual prompts at each symbolic length. A single-update cap scored 0/50 for three and five steps. A follow-up using the same document for one-, three- and five-step questions also passed all pairs on both compact checkpoints.
* [Swapping the latent state](../../experiments/eml_lm_scaling/adaptive_patch.py) between paired examples immediately after the changed edge switched both answers to the counterfactual targets on 50/50 three- and five-step pairs per seed. This diagnostic uses the true step and depth for intervention only.
* [Removing contextual backbone features](../../experiments/eml_lm_scaling/adaptive_ablate.py) while keeping the byte embeddings, recurrent head and vocabulary projection intact preserved 50/50 at both lengths. The causal backbone was dispensable for these symbolic answers.
* A separate strict run removed the direct embedding route during training and evaluation. Its contextual-only five-step scores were 45 and 0 after compact training, then 37 and 0 after language training. Seed sensitivity rules out a robust claim for this version.

## 3. Natural language follow-up

The [follow-up](../../experiments/eml_lm_scaling/adaptive_prose.py) starts from the compact answer checkpoints. It changes both the architecture and supervision. A convolution over neighboring states learns sender and recipient roles and direction. Training supplies source and destination byte offsets, intermediate answers and stop targets for 300 updates. Evaluation receives raw bytes only. This larger 228,103-parameter model had access to related active and reversed examples in training. It is exploratory and cannot replace the primary result.

| Test | Seed 7 | Seed 31 |
|---|---:|---:|
| Familiar two-step prose | 50/50 | 50/50 |
| Original new active template | 50/50 | 50/50 |
| Original reversed template | 41/50 | 50/50 |
| Fresh “gives a box to” | 50/50 | 50/50 |
| Fresh “received a box from” | 50/50 | 50/50 |
| Fresh “lends a pen to” | 50/50 | 50/50 |
| Fresh “borrowed a pen from” | 15/50 | 15/50 |
| Hand-authored stories | 7/10 | 6/10 |
| Same sender, two objects | 0/50 | 0/50 |
| Count transfers | 0/50 | 0/50 |
| Five symbolic links | 17/50 | 17/50 |

In the object test a single sender gives a bag and a box to different people. The question changes one word and keeps the final sender identifier constant. Neither model changed its top prediction on any pair. The current design matches an entity while missing the requested relation. A future test should condition each read on the full question and require object-specific answers on held-out verbs before scaling further.

## 4. External memory

[MarkdownMemory](../../experiments/eml_lm_scaling/profile_memory.py) stores one printable line per named fact in a dedicated profile directory. The caller explicitly chooses a key for retrieval. Edits replace the file atomically and reject unfamiliar files. Use a single writer and a trusted private directory. The file is plaintext, with no authentication, semantic search or synchronization. Deleting a key removes it from the current file and does not erase backups.

The [demo](../../experiments/eml_lm_scaling/adaptive_followup.py) used temporary synthetic profiles. Reloading the file into a new instance and asking about a two-transfer route returned T, then K after editing the fact, in both seeds. A second profile stayed empty and deletion survived reload. No personal data or persistent user profile was created. Model weights were unchanged.

## 5. Scale

Six concurrent single-thread CPU jobs trained from scratch for 32 updates with the same examples and a fixed 0.002 learning rate. Each used 4,096 text targets and 192 reasoning prompts. Both backbones had the same type of adaptive layer. Values include the layer in total parameter counts. RSS is process peak. Timing includes CPU contention. These are feasibility measurements only.

| Backbone | Total M | Training seconds | Peak MiB | Test nats/byte |
|---|---:|---:|---:|---:|
| Transformer 1.6M | 1.81 | 5.93 | 389 | 3.525 |
| EML 1.6M | 1.81 | 11.86 | 463 | 3.780 |
| Transformer 6.4M | 6.96 | 14.62 | 486 | 4.342 |
| EML 6.4M | 6.96 | 30.64 | 710 | 3.782 |
| Transformer 25M | 26.32 | 45.73 | 841 | 9.066 |
| EML 25M | 26.33 | 76.71 | 1,461 | 3.643 |

All six scored zero complete three-step pairs. The 1,024-byte language sample, single seed, short run and untuned learning rate cannot establish convergence or model superiority. No GPU, cloud training or FPGA measurement was used.

## Reproduce

Use the project CPU environment, pinned local corpus and seed 7 and 31 full-width checkpoints from [readout recovery](RECURRENT_MEMORY.md). The commands replace the corresponding ignored adaptive weights. [Recorded results](adaptive_results.jsonl) contain the per-seed gates, score curves, depth histograms, intervention outcomes, input hashes and resource measurements.

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
pkg=experiments.eml_lm_scaling
out=$(mktemp -d)
run_trial() { local module="$1"; shift; .venv/bin/python -m "$pkg.adaptive_$module" "$@"; }
for seed in 7 31; do
    for arm in answer assisted strict; do
        for phase in core language; do
            f="$out/$seed$arm$phase"
            run_trial lm "$seed" "$arm" "$phase" > "$f.log"
            run_trial eval "$seed" "$arm" "$phase" > "$f.json"
        done
    done
    run_trial prose "$seed" > "$out/roles$seed.log"
    for arm in answer roles; do
        run_trial followup "$seed" "$arm" > "$out/$seed$arm.extra"
    done
    run_trial ablate "$seed" > "$out/$seed.ablate"
done
run_trial patch > "$out/patch.jsonl"
run_trial depth > "$out/depth.jsonl"
for i in 3 4 5; do
    for kind in transformer eml; do
        run_trial scale "$i" "$kind" > "$out/$kind$i.scale"
    done
done
run_trial report "$out" > "$out/results.jsonl"
```
