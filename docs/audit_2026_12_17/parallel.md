# What can happen at the same time?

[Back to the audit](README.md) · [Simple flowchart](branches.svg)

**First reduce how much work exists. Then run independent work together.** Imagine 600 children asking different questions about the same book. One reader can show a page to 16 children at once. Everyone still sees the whole book. An index can let them skip pages. These are two different gains, and this repo can test both.

## 1. A measured improvement available today

[rank_targets](../../eml/rankers.py#L206) already builds the tree embedding bank once. Its loop scores one target at a time. [This benchmark](rank_batch.py) uses the same trained ranker and existing batched scores method with all 600 test classes and 862,118 candidate rows, 128 floats per row. The matrix multiply shares reads across questions.

| Targets per batch | Median seconds for 600 | Relative throughput | Different top choices | Different expected ranks |
|---:|---:|---:|---:|---:|
| 1 | 14.911 | 1.00× | reference | reference |
| 8 | 5.711 | 2.61× | 0 | 2 |
| 16 | 5.144 | 2.90× | 0 | 3 |

Median expected rank stayed 33.5. Maximum rank difference was one. Four Torch CPU threads, one warm-up, three rotated runs per size, shared workstation, [raw times and checkpoint hash](rank_batch.txt). Timed scoring, conversion, top choice and expected rank. Excluded corpus building, bank encoding, hit masks, features, proof and training. Other tests ran during part of the benchmark. This is a local throughput comparison, not single-query latency. The script holds full hit masks for comparison. Production should use sparse row indices or create masks per chunk.

**Recommendation.** Test batch 16 behind an option. Keep the scalar reference. Compare rank, tied rows, top-k sets and solved-at-budget decisions before switching. Re-score close contests in the reference path when strict order matters. Never use rounded score equality as mathematical evidence. Chunk candidate rows if memory is tight. Avoid broadcasting all 600 × 862,118 scores and masks at once.

## 2. Find mathematics with fewer complete trees

For a target t = exp(a) − Log(b), knowing a gives a lookup key for Log(b), namely exp(a) − t. Knowing b gives a lookup key for exp(a), namely t + Log(b). Both lookups can start now. Inverting exp can lose branches. Check the original expression at the end and retain unresolved cases separately.

```mermaid
flowchart TD
  T[Freeze question, domain, budget and probe split] --> B[Reuse signature and subtree banks]
  B --> A[Lookup and inverse joins]
  B --> R[Rank promising parts]
  B --> H[Fill blanks from partial answers]
  B --> M[Try macros and known laws]
  A --> Q[Merge by structure and domain]
  R --> Q
  H --> Q
  M --> Q
  Q --> F[Fast screen on search probes]
  F --> X[Fresh high precision points]
  F --> Y[Ball enclosures and branch checks]
  X --> J[Join evidence by candidate ID]
  Y --> J
  J --> L[Independent Lean batches]
  J --> N[Retain graded numerical candidates]
  L --> P[Audit axioms and exact statement]
  P --> W[Single ordered writer]
  N --> W
  W --> S[Freeze the next training split]
```

This is a proposed combined pipeline. Several components already work separately. While the GPU explores batch 3, CPU processes can check batch 2 and Lean can check selected survivors of batch 1. A theorem can also go directly to Lean if its statement is already known. Numerical screens are a scheduling choice.

| Where | Already present | Next parallel unit | Required synchronization |
|---|---|---|---|
| [Rust enumeration](../../eml-core-rs/src/eml_enum.rs) and [Python memoization](../../eml/enumerate_memo.py) | Rust splits join rows across scoped workers | Different ordered cost partitions, then blocks of pairs and probes | Finish required child banks, merge stable representatives before the next cost. EML is ordered. |
| [MITM](../../eml/mitm.py#L143), [IR decoder](../../eml/ir_mitm_decoder.py#L181) | Vector lookups, cost tiers and bounded chunks | Run both directions, different targets, wrapper families and small side terms against immutable tables | Prebuild lazy indices. Deduplicate both directions. A first result can answer “find one”. A minimum must wait for all cheaper work and state completeness assumptions. |
| [DAG macros](../../eml/dag_macros.py), [hunter](../../eml/dag_formula_hunter.py#L988) | Short tokens, scoped references, analytical residuals | Batch the active frontiers of different targets. Cache identical subgoals by domain, precision, probes, scope and remaining budget. | Keep each target's own priority queue and budget. Respect LET-before-REF and re-evaluate the expanded winner. |
| [DAG law expansion](../../eml/dag_expansion_diffusion.py#L660) | Microbatches states and scores blanks on both sides | Mask and reduce scores on device. Replace repeated per-token .item() reads with one shortlist transfer. | The current policy expands one chosen blank per state. Simultaneous commits to dependent blanks change that policy. Reparse after changes to bindings or budgets. |
| [Ruler](../../eml/ruler.py#L539) and [async miner](../../eml/gpu_async_miner.py#L759) | Parallel derivability jobs and a GPU producer with CPU workers | Give workers immutable rule snapshots, bounded queues and separate verification processes | Rule admission changes later derivability. Recheck against accepted earlier rules in stable order. Drain or explicitly mark cancelled tasks on shutdown. |
| [Discovery](../../eml/discovery_pipeline.py#L676), [fast prover](../../eml/fast_dag_prover.py) | Sequential survivor loop in one path, batched proofs in another | Use processes for numerical checks, then small independent proof shards sharing prebuilt dependencies | Reserve proof slots in original candidate order. The default 12 counts candidates, each may try several domains. Preserve timeout, domain, statement hash and per-theorem axiom audit. |
| [Registry](../../eml/registry.py) and reports | SQLite and per-run files | Many readers, worker-local buffers, one writer per destination | Transactional merge by exact identity. Never overwrite a run summary from two jobs. Use unique scratch and publish only completed results. |

**Most useful new experiment.** Hold out entire function classes and families before training. On identical targets compare cost order, inverse joins, execution-guided expansion, and a portfolio sharing a cache. Include an equal-total-work comparison and an equal-time comparison. Track partial states expanded, distinct finished trees, distinct DAG nodes, lookup and bank build cost, peak memory, fresh-point survivors, branch failures, Lean successes per hour, time to first proof and unsolved targets. Count cheap failed lookups too. Keep a fallback exhaustive tier for bounds. Use a fresh holdout after tuning.

A structural hash can merge identical recipes. A probe collision should retain alternative structures until checked, especially near zero and logarithm cuts. Keep empirical and proved rules separate. Do not let a successful test question become training data for its own next evaluation.

## 3. Parallelism inside a single expression

**Already implemented on the native GPU path.** The [Python compiler](../../eml/compiler_pipeline.py#L30) reports shared gate counts and widths by depth. The [Rust GPU executor](../../eml-core-rs/src/gpu.rs#L2375) builds actual dispatches across both gates at the same depth and input points. [TreeN](../../eml-core-rs/eml_core_rs.py#L1039) also has a batch interface. The [GR runner](../../experiments/run_gr_toroidal_bounce_discovery.py#L265) uses it. Python's [Arb evaluator](../../eml/circuit.py#L158) still visits gates in sequence. Profiling existing native dispatches and identifying eligible serial callers should precede any new scheduler.

Follow-up verification on AMD Radeon Graphics (RADV NAVI14) using Vulkan and 259 input points returned 3 gates, 2 levels, maximum width 2 and backend_used 2 for the two inner gates and their parent below. All 38 tests in test_gpu_engine.py, test_compiler_pipeline.py and test_tree_n_and_gpu_rollout.py passed. These confirm dispatch and correctness on tested inputs, not a timing gain for the fixture.

For E(E(x,1), E(y,1)), the two inner buttons can run together. The outer button must wait for both. For E(u,u) compute u once. In reverse differentiation both uses contribute to u's gradient. Collect both before propagating further.

I built the repository's [44-input Transformer fixture](../../experiments/transformer_circuits.py#L195) and grouped gates by earliest possible depth. Each leaf is ready at zero. A gate is ready one step after the later child. With p identical workers and a barrier after each level, steps equal the sum of ceil(level width / p). [Reproduction](checks.py) · [All cases](checks.txt)

| Addition / arithmetic | Work, one worker | Longest chain | Widest level | 8 workers | 16 | 32 | 64 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Real / compact | 1,971 | 350 | 45 | 412 | 363 | 354 | 350 |
| Total / compact | 1,967 | 350 | 45 | 411 | 363 | 354 | 350 |
| Total / total | 10,613 | 838 | 96 | 1,568 | 1,088 | 894 | 845 |
| Total / total, constants cached | 10,058 | 826 | 118 | 1,500 | 1,061 | 882 | 834 |

These are **dependency counts** under equal gate costs, no memory overhead and ideal scheduling inside each level. They are not measured hardware cycles. The zero-safe block has 10,613/838 ≈ 12.7× average available parallelism by this model. Its peak of 96 cannot keep 96 lanes busy throughout. With 32 workers the simple schedule comes within 56 steps of the theoretical minimum. Caching shifts levels, so peak width can rise.

Start with independent environments across each shared circuit, then compare depth batches with a ready queue. Reuse [Compiled.constants](../../eml/transformer.py#L282) per precision. Avoid a Python task per gate. [Circuit.evaluate_ball](../../eml/circuit.py#L158) changes flint context precision. Use separate processes for mixed precision and keep all branch diagnostics. For reverse mode use deterministic accumulation. Test zeros, cuts, duplicate children and near-cancellation against the serial path. A compressed repeated substitution can still require sequential state updates.

## 4. Models, data and applications

| Workload | Can overlap | Has to wait |
|---|---|---|
| Training | Prepare the next batch while computing the current one. Separate independent seeds, ablations and frozen checkpoint evaluations. Compute input and weight gradients from the same saved activations, old weights and upstream gradient. | Reduce gradients before the optimizer step. Keep old weights alive until the final reader finishes. Repack after updates. Do not train a later self-improvement round on unfinished labels. |
| Transformer | Query, key and value projections after normalization. Attention heads, independent rows and gate/up projections. Teacher-forced positions with the causal mask. | Scores require queries and keys. Weighted output needs values and normalization. SwiGLU needs both branches. Next layer needs the residual. Greedy token t+1 needs token t. |
| Memory | In [parallel_memory](../../experiments/eml_lm_scaling/parallel_memory.py#L131), compute embedding-only features alongside early layers. Partition candidate positions and merge exact global scores. | Joint selector and values need midpoint hidden states. Later blocks consume the gated sum. Each recurrent lookup uses the previous result. External retrieval has its own latency. |
| Generation | Share read-only weights across independent prompts or active sequences, keeping KV and positions separate. Batch prefill and group similar lengths. | Do not mix attention scales or KV histories between requests. Verify cached vs uncached logits. Distinguish time to first token, per-token latency and aggregate throughput. |
| Vision and token alignment | Render distinct scenes and views, cache frozen teacher features, evaluate independent folds and mismatched controls. | Pair by scene and transform. Fit alignments only on training folds. The moving teacher must correspond to the right update. Do not count repeated folds as independent samples. |
| Robotics, physics, rendering | Simulate independent action sequences, trajectories, parameter sets, rays or tiles. Batch independent quantum circuits, noise samples and product test suites. | Time steps within a trajectory depend on the previous state. Synchronize forces and reductions. Select the next action only after candidate scores. Use distinct output and build directories. |

Choose one dominant layer of CPU parallelism. A Python pool with a full Rust or BLAS thread pool inside every worker can lose throughput. Benchmark 1, 2 and 4 workers with bounded memory. Keep contention out of timing comparisons. Report queue depth, blocked time, device utilization and wall time with the same work completed.

<a id="hardware"></a>
## 5. Hardware

**Keep the local R1 configuration at 64 lanes and 14-bit weights for the next comparison.** The symbolic gate scheduling experiment above uses different units from R1 projection lanes.

| Archived comparison | What it isolates | Decision |
|---|---|---|
| [128 lanes and wider memory](../research/R1_PARALLEL.md) | 173.86M → 91.05M simulated clocks includes four times the bandwidth plus attention changes | Do not attribute 1.91× to arithmetic lanes alone. |
| [Fixed 64 bytes/clock](../research/R1_FIXED.md) | 151,235,569 → 150,580,185 clocks from 64 to 128 lanes, 0.433% saved for 83,108 extra logic LUTs | Spend the next experiment on delivery and reuse. |
| [Short executor](../research/R1_LOCAL.md) | 151,235,569 → 139,245,844 core clocks. Independent product logs issue on adjacent clocks. | Keep dependent exponent and reduction ordered. Profile remaining SwiGLU and rotation waits. |
| [Buffered interface plus short executor](../research/R1_LOCAL.md) | 289,941,078 → 183,779,330 AXI simulation clocks. Two internal ports accepted together for 41,817,551 clocks. | 36.61% joint reduction. Only one external transaction outstanding. Do not add this gain to the core result. |
| [Software training](../research/R1_SOFTWARE.md) | Reused weights and tiled gradients help both architectures. Randomized 16-token Radeon block step 79.74 ms dense vs 115.00 ms signed-log. | Compare full steps and matched baselines. [Scalar optimizer](../research/R1_LOCAL.md) takes 15 simulated clocks per weight. Inference lanes are not optimizer replicas. |

At the hypothetical 100 MHz clock, 84,513,584 lines at one per cycle already require 845 ms for two decisions, about 16.2× the recorded GPU time even before other costs. Buffering can hide bubbles but cannot move more bytes than that interface allows.

1. **Run the missing matched comparisons locally.** On the same AXI driver use short off/on × buffered off/on, identical stalls, fixture and memory cap. The four separate simulations can run concurrently in isolated directories if memory permits. Compare cycles, queues, request wait, response wait, arithmetic wait, traffic, hashes and faults. The core-only comparison cannot supply the missing AXI cells.
2. **Overlap movement and use.** Try prefetching the next immutable tile while consuming the current one. Sweep outstanding reads in simulation with tags, ordering, response capacity, cancellation and fault draining. Compare against the same byte cap first. Then vary independent bandwidth separately. Test repeated-request weight sharing as a throughput experiment, separate from single-request latency.
3. **Exploit prefill where it exists.** [Qwen tile reuse](../research/QWEN_TILE.md) saved 68.48% of weight traffic but 5.83% of cycles. [Wider prefill](../research/QWEN_WIDE.md) saved 43.97% of projection cycles with no single-token decode gain. Test long histories on both sides of the shared-attention limit of 4,096. Report the serial fallback separately.
4. **Require correctness before comparing speed.** For the unchanged two-decision fixture check 56 layer vectors, both logits, tokens 692 then 151649, exact baseline traffic where unchanged, drained queues, zero mapped DSPs and status 0x2f. For reuse, predict the new traffic separately. Check one accepted command write and three reads through the actual clock crossing, then routed timing and physical evidence before claiming a board gain. The local direct fixture bypasses that crossing.

## Suggested order of work

**Immediately in parallel** — repair the Arb evidence tests, reconcile the Lean manifest, validate batched ranking and run the isolated hardware comparison. None needs new training. Keep measurement windows separate on shared resources.

**After the evidence checks** — connect the existing inverse, ranker and hole-expansion paths to one bounded verifier queue. Compare proof yield per hour on a frozen holdout. Only then decide whether more model training, a larger bank or wider hardware buys the most.
