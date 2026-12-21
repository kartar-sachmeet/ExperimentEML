# ExperimentEML · What connects, what can run together

17 December 2026 · Working tree on main at d679ceb · [Handoff](../../HANDOFF.md) · [Project README](../../README.md) · [Flowchart](branches.svg) · [Parallel execution plan](parallel.md)

**Three questions organize the research.** Can we express and prove a rule? Can we guess a short recipe without drawing every possible tree? Can we use the same arithmetic to learn or run a model? The strongest immediate speed opportunity I measured is to score many math questions against one shared bank. The most important correctness work is to repair the evidence checks before putting more guesses through them.

![A two-input button leads to building proofs, guessing formulas and running models](branches.svg)

Think of a machine with two sockets. Plug in x and 1. The machine returns exp(x) because Log(1) is zero. If a recipe uses that answer twice, draw the box once and run two wires from it. If you only know the answer, work backwards to guess what went into the sockets. A model can help pick the next guess. A proof checker answers a different question, whether the recipe works for **every** allowed input.

## Audit findings in priority order

### 1. The proof collection is larger than the proof coverage in CI

I reproduced the [workflow](../../.github/workflows/ci.yml) import check against the working tree. Eight top-level modules are missing from [EML.lean](../../lean/EML.lean). They are BigDagLaws, CrackedLaws, OvernightLaws, ProposedLaws, RunPod2HLaws, RHBlockFamilies, RHPrimeBlocks and RHTwoAdic. The workflow's assertion fails on this source layout. Including the parts under those umbrellas, **32 of 166** Lean files fall outside the root's ordinary import graph. The seven explicit build targets in CI reach just **17** by the same static count. This measures source dependencies. It says nothing about which other modules may have compiled in separate runs.

The [ledger](../../eml/ledger.py) counts 4,889 theorem and 75 lemma declarations by regex. It reports `lean_clean=False` because all six occurrences of `sorry` it found are prose in block comments. Its line-comment removal misses these. Neither the raw 4,964 nor the README's older 4,382+ badge establishes a fresh kernel check. The workflow step named for checking axioms only checks imports in its Python body.

**Repair order** — decide which modules belong in the public root, build the remainder explicitly, compare the complete module manifest against the expected set, and audit actual declaration dependencies for disallowed axioms. Retain the [candidate verifier](../../eml/lean_verify.py) allowlist of propext, Classical.choice and Quot.sound. Keep build errors, timeouts and unproved claims distinct. Check the separate polly/ci-lean-audit worktree before implementing. [Static results](checks.txt)

### 2. A numerical pass can be mislabeled as Arb evidence

[verify_arb_100digits](../../eml/discovery_pipeline.py#L572) computes its pass flag from at least two successful numerical comparisons and maximum relative error below 1e-60. It swallows ball evaluation failures and ignores both the enclosure count and reported logarithm cuts when setting the flag. With all ball calls forced to raise on x = x, I still got `arb_passed=True`, six comparisons, zero enclosures. This affects reporting and eligibility for Lean jobs. It cannot make Lean accept a false theorem.

| Experiment 11 stage 4, in file order | Archived zero enclosures | Fresh zero enclosures | Points passing the circuit cut guard | Archived Lean |
|---|---:|---:|---:|---|
| 1 · real-line | 0/6 | 6/6 | 6/6 | deferred_large_macro |
| 2 · real-line | 0/6 | 6/6 | 0/6 | deferred_large_macro |
| 3 · global | 0/6 | 6/6 | 0/6 | deferred_large_macro |
| 4 · real-line | 0/6 | 6/6 | 0/6 | deferred_large_macro |

The [archive](../../experiments/exp11_discover_math_summary.json#L195) says four passes and zero Lean verifications for this stage. [Replay](checks.py) used the serialized trees and current deterministic points. The archive lacks the diagnostics needed to explain the difference. A failed sufficient guard leaves the branch unresolved. It does not refute the formula. Even a correct ball containing zero permits a small nonzero difference. 256 bits corresponds to about 77 decimal digits of working precision, and enclosure width determines actual accuracy.

**Repair order** — record requested, evaluated, enclosed and branch-safe points separately. Preserve exceptions. Require finite, suitably narrow enclosures and resolved cuts at all required points for that grade. Add missing-backend, cut, pole, nonfinite and deliberately false near-match tests. Run independent fresh points before admission. [Layer discovery](../../eml/layer_discovery.py#L1022) and [async mining](../../eml/gpu_async_miner.py#L235) use a different threshold of at least one zero enclosure. Reconcile their labels independently. Keep a Lean proof attached to its exact trees, domain and source hash.

### 3. The repo measures three different meanings of “found”

* **Retrieval.** [Experiment 9](../../experiments/exp9_rankers_summary.json) scores a bank of 862,118 trees over 1 and x. Across 600 held-out classes, the median expected first matching rank is 175,718.35 by size, 431,502.5 by ID embedding and 33.5 by compositional tree embedding. The code learns how parts combine. Unseen ID rows get zero vectors. These are probe classes with expected tie breaking. The ranker still scores the bank. It does not prove an identity in 34 operations.
* **Generation.** [Experiment 33](../../experiments/exp33_size_diffusion_summary.json) gives 120 size-seven questions a budget of 300 each. Execution-guided best-first expansion choosing the most confident blank solved 74.17%, versus 60% choosing leftmost, 18.33% for structural best-first with confidence ordering, and 67.5% for the residual decoder. The learned size predictor on the masked model got 6.67%, even supplying the true size reached only 10%. On this split, using partial answers helped more than predicting length alone.
* **Bigger formulas.** [Experiment 36](../../experiments/exp36_dag_formula_hunter_summary.json) reports 45/50, 27/50 and 13/50 for sizes 1–6, 7–12 and 13–16. The [hunter](../../eml/dag_formula_hunter.py#L1036) accepts probe agreement at tolerance 1e-6. The [runner](../../experiments/exp36_dag_formula_hunter.py#L178) computes the median of six guesses on the last split **only among the 13 successes**. For all 50 the median is beyond the budget. Use solved-at-budget and include failures. These splits differ from Experiment 33.
* **Proof.** A rewrite path in [ruler](../../eml/ruler.py) can depend on sampled domain guards and an unwinding test. It is a useful filter. Only the corresponding checked statement establishes a theorem. A short construction supplies an upper bound. A pruned search missing smaller answers supplies a conditional search bound. See [MITM](../../eml/mitm.py#L130), [trust policy](../../TRUST_BOUNDARY.md) and [errata](../../ERRATA.md).

### 4. Model results depend on which part actually uses EML

The native byte assistant, the arithmetic substitution experiments and the imported language models do not form a progression of trained checkpoints. The [chat comparison](../research/EML_CHAT.md) shows the native 100M assistant answering “hi” with an EML definition while Qwen greets the user. A good scaling fit on the recorded training distribution does not establish instruction following. [Attention parity](../research/ATTENTION_PARITY.md) also shows why comparing legacy LogMuP directly with a standard Transformer confounds architecture and arithmetic.

The [adaptive trial](../research/ADAPTIVE_VERDICT.md) got 50/50 on five symbolic links for both primary seeds, 1/50 and 5/50 on familiar prose and 0/50 for counting. The [long-context trial](../research/SELECTIVE_CONTEXT.md) uses synthetic byte lookup. The [recurrent reader](../research/RECURRENT_MEMORY.md) uses frozen embeddings and copies from input separately. Keep external search, a trained reader and an integrated LM head on separate scorecards.

### 5. Hardware throughput is constrained by moving data and by control correctness

The 17 December [local report](../research/R1_LOCAL.md) supersedes the earlier fixed-bandwidth estimate. The [physical run](../research/R1_CLOUD.md) gave the two correct decisions but status 0xaf on all three attempts, including command denied. The corrected local path produced 0x2f. The board result remains diagnostic. The 11.371 s vs 52.28 ms GPU comparison concerns just that fixture. A standalone routed core, an interface simulation and an integrated board are different tests. [Detailed bottlenecks](parallel.md#hardware)

### 6. Reproducibility depends on the workspace

This audit includes pre-existing local edits and untracked evidence. Current R1 local, cloud and F2 directories, the two isolated studies below and the [tool index](../TOOL_INDEX.tsv) were outside the tracked snapshot. The ranker checkpoint is ignored. The local registry has 261,880 token rows, distinct from the historical 261,876-class depth sweep and the 862,118-row Experiment 9 bank. Preserve a revision, source manifest, toolchain, checkpoint hashes, seeds, probe sets, and evidence per run. The home filesystem had roughly 1.1 GB free at inspection. Check output capacity before launching parallel writers. The handoff records an earlier truncated trace.

There are also literal Git branches. The other local worktrees cover feature/emlc-gate-jump and polly/{ci-lean-audit,docs-claim-wording,fix-bilinear-cl30-overflow,fix-laws-soundness}. Those are separate revisions. Review changes there before redoing or relying on them. No branches were merged.

## How the code fits together

| Family | Start here | What crosses the boundary |
|---|---|---|
| Representation · experiments 1–4 | [tree](../../eml/tree.py), [TreeN](../../eml/tree_n.py), [canonical](../../eml/canonical.py), [Gödel IDs](../../eml/godel.py), [registry](../../eml/registry.py) | Ordered syntax, general variable sets, reversible structural IDs, sampled signatures and a chosen representative. Different recipes for the same function can have different IDs. |
| Shared evaluation | [Circuit](../../eml/circuit.py), [apply](../../eml/apply.py), [dual](../../eml/dual.py), [Rust](../../eml-core-rs/src), [Math IR](../../eml/math_ir.py) | Repeated expressions share a node. Substitution composes programs. Derivatives reuse intermediate values. Compact program size and execution time are different quantities. |
| Construction · 5–7 | [inverse](../../eml/inverse_search.py), [MITM](../../eml/mitm.py), [spine](../../eml/spine.py), [IR decoder](../../eml/ir_mitm_decoder.py) | Work backwards from values, join indexed halves, or enumerate small side branches along a path. Check branch conventions after lowering. |
| Laws · 8 and later | [laws](../../eml/laws.py), [schemas](../../eml/schemas.py), [sectors](../../eml/sectors.py), [anti-circle](../../eml/anti_circle.py), [Lean](../../lean/EML) | Candidate equalities, domain restrictions, possible novelty and proof obligations. Distinguish principal Log, a lifted log and equality modulo 2πi. |
| Learned math · 9–13, 33–39 | [corpus](../../eml/corpus.py), [rankers](../../eml/rankers.py), [pipeline](../../eml/discovery_pipeline.py), [prover](../../eml/fast_dag_prover.py) | Predict a formula or a law, test it, then optionally prove it. Only admitted training examples feed a later round. |
| Typed discovery and applications | [notation](../../eml/notation_predictor.py), [operators](../../eml/operators.py), [compiler](../../eml/compiler_pipeline.py), [decompiler](../../eml/decompiler.py) | Algebra, bra–ket notation, circuits, matrix operations and physics can supply search targets or consume recipes. Equivalence depends on the chosen algebra. |
| Evidence and visualization | [ledger](../../eml/ledger.py), [atlas](../../eml/atlas_server.py), [dashboard](../../dashboard), [experiments](../../experiments) | Reports, proof artifacts and run summaries are views of evidence. Inspect the actual acceptance predicate before trusting a label. |

The numbered experiments branch out. 14–21 cover typed identities, algorithm search, quantum and numerical challenges. 22–24 cover argon and integrators. 25–29 revisit bilinear kernels, integrators, universality, quantum algorithms and complexity. 30–32 include Held–Karp, Dales–Żelazko and Hardy–Littlewood studies. There are two exp32 names. 33–39 include both learned search and quantum work, and 40 decompiles examples. Use the filename and run configuration as the key. The separate continuous-model series also starts at 1.

## Model family tree by distance from the formula

| What it learns or changes | Code and evidence | How directly EML participates |
|---|---|---|
| Rank known formulas | [TreeEncoder, IdEncoder, TargetEncoder](../../eml/rankers.py) | Trees are the objects being scored. A conventional learned network embeds them. |
| Write new formulas | [prefix](../../eml/decoder.py), [improved](../../eml/decoder_improved.py), [residual](../../eml/decoder_residual.py) | Predict syntax one token at a time. The residual model uses partial execution to tell the next subtree what it must achieve. |
| Fill blanks and invent laws | [tree diffusion](../../eml/tree_diffusion.py), [size and expansion](../../eml/size_diffusion.py), [law proposer](../../eml/law_proposer.py), [DAG diffusion](../../eml/dag_expansion_diffusion.py), [hunter](../../eml/dag_formula_hunter.py) | A bidirectional model can inspect both sides. LET and REF share work, including across sides. Branch and scope checks still constrain expansion. |
| Express Transformer math exactly on a stated domain | [transformer](../../eml/transformer.py), [Lean contracts](../../lean/EML/Transformer.lean), [matched byte model](../research/EQUIVALENCE.md) | Compile small blocks or preserve another model's function under an arithmetic change. Compact gadgets have excluded inputs. |
| Train new sequence models | [models](../../experiments/eml_lm_scaling/models.py), [continuous Rust](../../eml-core-rs/src/continuous_train.rs), [scaling](../../experiments/EML_LM_TRACK_B_SILICON_AND_SCALING_LAW_PROOF.md) | Standard controls, signed EML blocks, LogMuP, exact-attention variants and optimizer substitutions. Test architecture, precision and optimizer separately. |
| Add memory or reasoning | [integrated](../research/INTEGRATED_TRIAL.md), [variable offset](../research/PARALLEL_MEMORY.md), [transfer](../research/TEACHING_TRANSFER.md), [adaptive](../research/ADAPTIVE_VERDICT.md) | Fixed offsets, learned selection, recurrence, and conditional depth have different data access. A dense readout makes a hybrid. |
| Execute pretrained weights | [Qwen](../research/QWEN_EQUIVALENCE.md), [R1](../research/DEEPSEEK_R1.md), [V4.1 toy](../research/V41_DEEPSEEK_EML.md) | Keep the tokenizer, learned weights and architecture. Change numerical representation and execution. V4.1 here uses synthetic weights. |
| Vision and control | [JEPA and MPC](../../experiments/run_exp2_jepa_robot_mpc.py), [panoramic vision](../../experiments/jepa_2_0/JEPA_2_0_360_REPORT.md), [ViT-L transfer](../../experiments/jepa_2_0/VITL_TRANSFER.md) | Predict features, compare rollouts, or adapt part of a pretrained encoder. A frozen teacher and a small trained student supply different evidence. |
| Cross-modal alignment | [isolated prototype](../../universal_tokenization/HANDOFF.md), [results](../../universal_tokenization/BENCHMARK_RESULTS.md) | Tests whether shared factors can be aligned across views. Identical observations can hide different labels. A one-seed checkpoint probe or packing test does not establish end-to-end transfer. |

**Other branches worth keeping visible.** [Infinity algebra](../../infinity_algebra/EML_CONTEXTS.md) explores what survives cancellation with branch information. Its two-node separation argument uses pair-specific auxiliaries. [Physical and geometric studies](../FULL_RUN_DISCOVERY_AND_EMERGENCE.md) include GR, materials and radiation. [Products](../../EML-based%20Products/README.md) package certification, quantization, safety, debate, bilinear kernels, FHE/ZK, integrators, phototherapy, QEC scheduling, quantum circuits, syzygy sensing and analog implementations. Each needs its own controls and acceptance tests. [Generated hardware](../../generated_hw) is downstream of generators. The scalar [B1+B2 trainer](../../hardware/eml_training/integrated_b1_b2/README.md) and R1 inference engine are separate systems.

## Verification scope

I inspected the handoff, README, inventory, trust and error notes, selected source and saved research records, local worktrees, CI, registry and proof imports. This is a repository-wide architectural review with targeted execution. It does not certify every file, every product, every model or every proof. No paid runs, remote operations, retraining or board runs. No changes to existing implementation or evidence.

From the project root, the first test command yielded 151 passed, 2 skipped and 17 passing subtests. The second ran both skipped cases successfully. The two scripts reproduce the analysis with local dependencies and the existing checkpoint. [Checks output](checks.txt) · [Timing output](rank_batch.txt)

```bash
OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 .venv/bin/python -m pytest -q tests/test_{r1_parallel,r1_local,r1_fixed,r1_results,mitm,ir_mitm_decoder,laws,lean_verifier,circuit,dag_macros,law_proposer}.py
EML_LEAN_TESTS=1 .venv/bin/python -m pytest -q tests/test_laws.py -k 'known_laws_prove_in_lean or exp_lifted_law_proves'
.venv/bin/python docs/audit_2026_12_17/checks.py
.venv/bin/python docs/audit_2026_12_17/rank_batch.py
```
