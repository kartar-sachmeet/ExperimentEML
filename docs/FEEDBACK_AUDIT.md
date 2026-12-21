# Where ExperimentEML feeds its own results back

[Mining to formula search](research/MINING_FEEDBACK.md) · Reuse shared expressions in the decoder and trace their source families.

[Hardware feedback](research/HARDWARE_FEEDBACK.md) · Pass a representative probe batch to compare both DAGs on CPU or Vulkan before mining.

**18 December update.** [Lean-checked compiler rewrites](research/VERIFIED_REWRITES.md) · Enable `verified_rewrites=True` to optimize shared outputs before scheduling and mining. The new route closes a local optimization loop. Counts below describe the original 17 December snapshot.

17 December 2026 · [Search guide](TOOL_INVENTORY.md) · [All routes and opportunities](TOOL_ROUTES.tsv) · [Reproduction](../scripts/audit_feedback.py)

**The best first connection is proof retrieval.** The repo already knows how to learn from successes. Different consumers disagree about which results are available. Resolve that disagreement before feeding all discoveries into training or the compiler.

A loop here means a result changes a later decision within the named workflow. Counts refer to one audited connection per route. They are neither an exhaustive call graph nor an estimate of how much compute is reused. Status describes source and saved evidence. No new training or hardware run was required.

| Classification | Routes in this workspace | What qualifies |
|---|---:|---|
| closed | 5 | A later iteration consumes the updated state. |
| handoff | 24 | Another stage uses the output. A return path to the producer was not established on this route. |
| manual | 2 | A person interprets measurements and chooses a subsequent design. |
| report | 15 | The traced path ends at a report, check or display. Other consumers may exist. |

Each row in the route table identifies output, current consumer, evidence and a possible reuse. The generated index associates those classifications with files. One file can participate in several routes. Four studies are optional across checkouts. Interpret a label at route level, especially for shared files.

```mermaid
flowchart LR
  A[Decoder] --> B[Match a pool class]
  B --> C[Enlarge training set]
  C --> A
  D[Law proposer] --> E[Lean and axiom checks]
  E --> F[Add accepted laws to the book]
  F --> D
  F --> G[Novelty filter]
  F --> H[Selected proof retrieval]
  I[Later proof modules] -. reconcile exact statements .-> H
  H --> J[Try proof strategies]
  J --> K[Update tactic scores]
  K --> J
  E -. guarded rewrite trial .-> L[Compiler]
  L --> M[DAG schedule and costs]
  M -. choose cheaper targets .-> D
  N[Hardware profiles] -. calibrate cost .-> L
```

Solid arrows describe observed data flow. Dotted arrows are proposed work. The hardware optimizer loop below is independent of the symbolic cycles.

## Five returns that already work

1. **Decoder.** [Experiment 9](../experiments/exp9_decoder.py#L109) checks a candidate against its enumerated class, adds pool hits and retrains. The [record](../experiments/exp9_decoder_summary.json) goes from 15,301 to 15,619 to 16,533 training rows. Solved within 10,000 guesses on 600 held-out classes goes from 53.3% to 77.3% to 82.3%. These are probe matches. The later rounds include training examples at test sizes. Extra training steps confound a causal claim about feedback alone.
2. **Residual decoder.** [Experiment 11](../eml/discovery_pipeline.py#L177) adds 140 pool hits to 15,370 rows. The [next evaluation](../experiments/exp11_discover_math_summary.json) moves from 54 to 56 of 100 and finds zero further pool hits. The loop stops. Keep failed frontiers for diagnosing why search stalls, with timeouts separate from counterexamples.
3. **Law proposer.** [Corpus reconstruction](../eml/law_proposer.py#L1722) reads the updated book after [Lean acceptance](../eml/law_proposer.py#L1888). The [three rounds](../experiments/exp9_law_proposer_summary.json) added 7, 20 and 33 entries. The final 33 need another run to affect the next corpus. [Weighting](../eml/law_proposer.py#L1049) depends on origin. The [JSON loader](../eml/law_proposer.py#L323) defaults all loaded entries to seed origin and round zero. Check restoration logic for each runner before treating a restart as equivalent.
4. **Proof strategy.** [The synthesizer](../eml/proof_synthesizer.py#L723) ranks tactics, compiles attempted proofs and updates scores before the separate axiom audit. This is in-run adaptation to compilation. Reward audited success separately. A missing tool, a timeout and an invalid strategy deserve different labels.
5. **Local R1 optimizer.** [Training replay](../hardware/r1_local/training.py#L21) passes updated weights and both moments into step two and checks them against an emulator. [Result](research/r1_local/training.json) covers one key projection with software gradients and a simulated optimizer. This does not measure a complete Transformer training step.

## The proof handoff worth repairing first

Five JSON books contain **635 rows** in aggregate, of which 554 say proved and 81 say conjecture. Counting rows does not establish uniqueness or theorem validity. The [seed file](../laws/rules_n6_xy.json) accounts for all 81. Of those, 61 already record a proof after exponentiating both sides. That is weaker than equality of the original expressions.

[Experiment 34](../experiments/exp34_crack_conjectures.py#L67) separately reports all 81 resolved and writes [Lean parts](../lean/EML/CrackedLaws.lean). I matched all 81 names and regenerated the exact 81 theorem headers from the seed trees and domain profiles. These matched source text, including guards and both definedness assumptions. This check does not rebuild Lean or certify dependencies.

Consumers diverge at that point.

- [Experiment 35](../experiments/exp35_overnight_rocm_sweep.py#L173) sets every seed status to proved in memory. It relies on a historical result instead of checking each binding.
- [LemmaIndex](../eml/proof_synthesizer.py#L205) filters the seed and proposed JSON books by direct proof status and separately records lifted lemmas. Its JSON loop misses the 81 status upgrades and the later books.
- [Experiment 39](../experiments/exp39_crack_big_boys.py#L93) merges earlier books for novelty. [Experiment 40](../experiments/exp40_physics_ml_quantum_decompile.py#L114) reads large laws to simplify selected examples. Neither action establishes rewrite eligibility.
- [Compiler](../eml/compiler_pipeline.py) compiles first and audits candidate laws afterward. The returned audits do not rewrite that compilation.

**First experiment.** Create a read-only manifest keyed by exact ordered tree bytes, theorem, guards, definedness, source hash and toolchain. Rebuild named modules, audit allowed axioms and reject unresolved or mismatched entries. Compare current retrieval against manifest-backed retrieval on unseen families with fixed tactic and time budgets. Exclude the target theorem and any dependent proofs to prevent circular evaluation. Track unique audited successes, timeouts and elapsed time. Do not promote entries by name, rewrite source JSON in place or erase historical grades.

## Where feeding results back could invalidate the benchmark

Replaying the current standard splits found **two classes from the 400-item Experiment 11 discovery pool in Experiment 9's test set**. This shows a risk when combining experiments. It does not establish that either class was solved or used to train the archived Experiment 9 model. Each checked local pool is disjoint from its own test split.

[Experiment 11 stage 2](../experiments/exp11_discover_math.py#L135) also deliberately uses 25 test prompts plus 25 pool prompts after the stage 1 evaluation. Feeding those proposals back into training would compromise a repeat evaluation on those test classes. The replay excludes both test sets and Experiment 11 validation, leaving 25 of those 50 direct prompts. The audit reconstructs the current prompt selection and checks class overlap. It cannot identify semantically equivalent descendants on its own.

For a shared loop, freeze a family-level holdout before mining. Propagate source class and split through rewrites, macro expansion and generated descendants. Reject evaluation ancestry before training. Persist the class bank and probe version with every ID. Never treat a failed proof as a false identity. Keep numerical matches separate from proofs. The audit guard is diagnostic and does not change existing trainers.

## Next two experiments

- **Compiler to search.** After proof admission, compare original and rewritten joint DAGs on identical domains. Measure unique gates, depth, peak live values and actual latency. Reject a local simplification that destroys shared work or changes definedness. Feed measured winners to the proposer as cost labels.
- **Hardware to compiler.** Keep fixture, precision, clock and bandwidth fixed. Carry level IDs through the [Champion vector export](../hardware/eml_fpga/champion_v2_afi/vectors.py#L70) into traces. Attribute waits to levels before changing scheduling. Keep [R1 command scheduling](research/R1_CONTROL.md) separate. Its measurements can guide model-specific planning without pretending arbitrary DAGs already execute there.

## Reproduce

```bash
python3 scripts/tool_index.py --feedback
python3 scripts/tool_index.py --feedback closed --json
python3 scripts/tool_index.py --feedback compiler
python3 scripts/audit_feedback.py
.venv/bin/python scripts/audit_feedback.py --headers --splits
```

The standard-library audit checks round growth, book counts and name correspondence. The optional project environment regenerates theorem statements and rebuilds standard split membership. Neither command edits evidence. These tests complement the [repository audit](audit_2026_12_17/README.md).
