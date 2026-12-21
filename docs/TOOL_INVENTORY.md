# Find an existing ExperimentEML tool first

**New to the repo?** [Start here](../START_HERE.md) for the architecture, current experiments and required checks.

[Mining to formula search](research/MINING_FEEDBACK.md) · Reuse shared expressions in the decoder and trace their source families.

[Hardware feedback](research/HARDWARE_FEEDBACK.md) · Pass a representative probe batch to compare both DAGs on CPU or Vulkan before mining.

[Lean-checked compiler rewrites](research/VERIFIED_REWRITES.md) · Enable `verified_rewrites=True` to optimize shared outputs before scheduling and mining.

Start with the current [handoff](../HANDOFF.md). Use the [live search](../scripts/tool_index.py) from the repository root with Python 3.11 or newer and Git. It uses the standard library and does not import project code, run tests or contact remote services. The [portable index](TOOL_INDEX.tsv) works with text search. The [route table](TOOL_ROUTES.tsv) connects implementations with checks, reports and limits on what each report shows.

## Search before writing another implementation

```bash
python3 scripts/tool_index.py wavefront FPGA
python3 scripts/tool_index.py predict math
python3 scripts/tool_index.py --trace eml/tree_n.py
python3 scripts/tool_index.py --trace eml-core-rs/src/gpu.rs
python3 scripts/tool_index.py --refs wavefront_programs.json
python3 scripts/tool_index.py --calls
python3 scripts/tool_index.py --feedback closed
python3 scripts/tool_index.py --feedback hardware-feedback
python3 scripts/tool_index.py --feedback compiler
python3 scripts/tool_index.py --coverage
```

- **Search** matches all words together across filename, symbols, summary, aliases, backend and status. Try `parallelism`, `simultaneity`, `R1 diagnostic`, `TreeN`, `Lean axioms`, `JEPA` or `product`. Read the boundary on each result. A related route can explain why two systems differ.
- **Trace** shows file-level links in both directions with source lines, plus associated checks and evidence. Follow imports into wrappers and native bindings. Similar filenames are suggestions only.
- **Refs** finds literal names with line numbers in source, including comments and strings. It can locate fixture readers missed by a symbol list. For text inside reports use `rg -n -i 'wavefront' docs/research experiments -g '*.md' -g '*summary.json'`.
- **Calls** finds Python calls to selected compiler, evaluator and rollout APIs, including direct import aliases. The backend column shows the written keyword expression. A dash means no explicit keyword, including positional calls. Resolve auto selection and configuration in the runner. An occurrence in a test establishes test coverage only after running that test.
- **Feedback** follows outputs into current consumers and lists potential reuse separately. Filter by closed, handoff, manual, report or keywords. [Audit and evidence](FEEDBACK_AUDIT.md).
- **Coverage** lists the active routes, counts of files with curated links versus indexed source files by directory, and Python parse errors. These are documentation counts, not runtime execution percentages. Append `--json` to any read query to get structured results.

Before concluding a feature is absent, inspect the implementation, a caller, tests, the relevant saved result and the current worktree. For example, search `wavefront`, follow `--refs eml_gpu_eval_dagn_batch` through the Python binding, and inspect `--trace hardware/r1_system/system.sv` separately. Do not assume that every consumer of a compiled tree runs the GPU scheduler.

## Compiler and parallel execution map

| Path | What actually happens | Where to verify |
|---|---|---|
| [Python compiler](../eml/compiler_pipeline.py) | Builds shared depth statistics and optionally selects a plan with CPU or Vulkan timings. | [Schedule tests](../tests/test_compiler_pipeline.py) |
| [Circuit](../eml/circuit.py) | Shares nodes and visits them in order for Arb. | [Circuit tests](../tests/test_circuit.py) |
| [GPU](../eml-core-rs/src/gpu.rs) and [TreeN](../eml/tree_n.py) | Native wave dispatch can span independent gates and input points. Check the actual backend. | [Device tests](../tests/test_gpu_engine.py), [rollout tests](../tests/test_tree_n_and_gpu_rollout.py), [GR caller](../experiments/run_gr_toroidal_bounce_discovery.py) |
| [Neon RTL](../hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v) | Shared wavefront control broadcasts instructions to SIMD lanes. | [Driver](../hardware/eml_fpga/arch_neon_array/sim_driver.cc), [simulation](../hardware/eml_fpga/arch_neon_array/cxxrtl_sim_report.json) |
| [Champion vectors](../hardware/eml_fpga/champion_v2_afi/vectors.py) | Reads a [fixture](../hardware/eml_fpga/fixtures/wavefront_programs.json) and flattens levels for replay. | [Harness](../hardware/eml_fpga/champion_v2_afi/verify.sh), [simulation](../hardware/eml_fpga/champion_v2_afi/cxxrtl.json) |
| [R1 controller](../hardware/r1_control/control.sv) | Sequences model-specific commands. Bank parallelism and shared attention do not imply general DAG dispatch. | [Composition](../hardware/r1_system/system.sv), [controlled replay](research/R1_PARALLEL.md) |

## From another model's embeddings to training

**The training paths already exist.** First decide what must be preserved. A matching hidden dimension alone does not preserve the vocabulary, coordinate basis, attention or output head.

| Objective | Reuse | Boundary and evidence |
|---|---|---|
| Train a byte LM | [models](../experiments/eml_lm_scaling/models.py), [sweep](../experiments/eml_lm_scaling/run_scaling_sweep.py), corpus, scaling_fit, joint_local, [optimizer](../experiments/eml_lm_scaling/optimizer.py) | Standard, Signed4, LogMuP and shift variants have different contracts. PairEmbedding and byte_patches handle byte grouping. The DAG compilers in models cover selected slices. See [Track B](../experiments/EML_LM_TRACK_B_SILICON_AND_SCALING_LAW_PROOF.md). |
| Preserve an existing Transformer while changing arithmetic | [EquivalentLM](../experiments/eml_lm_scaling/equivalent.py), equivalence_run, equivalence_circuit, equivalence_eval, [tests](../tests/test_equivalence.py) | [Three matched 240-step runs](research/EQUIVALENCE.md) used identical initial byte-model weights and inputs. GELU and signed decomposition have range limits. |
| Train on foreign vectors | [alignment and injection](../universal_tokenization/integration.py), [core](../universal_tokenization/core.py), [adapter experiment](../hardware/r1_cloud/adapter.py), readout_recovery | Keep the source tokenizer. Map the basis and width, align positions and define targets for the destination head. The 1,536→32 gradient check uses synthetic labels and a frozen, freshly initialized byte model. Evaluate on held-out paired examples before claiming transfer. |
| Preserve a Qwen or DeepSeek checkpoint | [Qwen](../experiments/eml_lm_scaling/qwen_equivalence.py), [R1](../experiments/eml_lm_scaling/deepseek_r1.py), qwen_integer, qwen_prepacked_format, qwen_prepacked, qwen_hbm, r1_hbm, r1_control | Check the pinned files first. Use the original embeddings, positions, normalization, GQA, FFN and output head. Compare [floating](research/QWEN_EQUIVALENCE.md) and [R1](research/DEEPSEEK_R1.md) outputs. V4.1 has a separate [toy reference](research/V41_DEEPSEEK_EML.md). |
| Update real R1 weights | [projection SGD](../hardware/r1_training/bench.py), [SignedLinear and block step](../hardware/r1_cpu_block/bench.py), [GPU block](../hardware/r1_gpu_block/bench.py), confirm.py | [Matched block results](research/R1_SOFTWARE.md) supersede projection-only performance. Reuse the dense oracle, dX, dW and parameter checks. Repack changed weights for inference. The block test covers layer zero and a regression target. |
| Exercise hardware backprop and optimizer | [integrated trainer](../hardware/eml_training/integrated_b1_b2/README.md), ref_trainer, verify.generate, bench.cc, [board.check](../hardware/eml_training/integrated_b1_b2/board.py) | B1 backward cell, B2 streamer and fused LSE work are in [eml_training](../hardware/eml_training). Check each memory snapshot against the bit oracle. This program trains a scalar chain. Feeding it one component cannot demonstrate a Transformer update. |

Next hardware training test should compare one existing R1 projection's forward, input gradient, weight gradient and updated parameters against the existing software oracle before expanding to a block. The scalar chain trace and cached inference throughput cannot establish training latency. For a foreign input adapter, start with the paired split and negative controls in [universal_tokenization](../universal_tokenization/HANDOFF.md).

## Hardware and execution

| Stage | Where to start | Check before reuse |
|---|---|---|
| Gate and arithmetic | [gate](../hardware/eml_gate.py), [FPGA](../hardware/eml_fpga), [array](../hardware/eml_array), [formal](../hardware/eml_fpga/formal), experiments/romless_lane | Compare LNS, hybrid, array, champion and trap-free versions. Keep formal mutant failures separate from passing designs. Older [F2 reports](../experiments/aws_f2_results) apply to their named tops. |
| Qwen to R1 | [fixed](../hardware/qwen_fixed), [stream](../hardware/qwen_stream), [HBM](../hardware/qwen_hbm), [R1 system](../hardware/r1_system), r1_exec, r1_attention, r1_control, r1_external | Use existing packing, quantization, fixtures, KV layout and memory replay. See [system](research/R1_SYSTEM.md), [benchmark](research/R1_BENCHMARK.md) and tests/test_r1_*. |
| Lane count and board interface | [parallel](../hardware/r1_parallel), [F2](../hardware/r1_f2), [cloud](../hardware/r1_cloud) | [Fixed bandwidth](research/R1_FIXED.md) selects 64 lanes. Reuse overlay.prepare, shell_stage, reference_clock, bridge, smoke, host and check scripts. Distinguish [standalone](research/R1_VIVADO.md), [HDK](research/R1_HDK.md) and [shell/GPU](research/R1_CLOUD.md). |
| Local qualification | [offline runner](../hardware/r1_local/run.sh), [five comparisons](research/R1_LOCAL.md) | Reuse the fixed-64 trace, buffered ATG replay, codebook sweep, cell mapping and B1 optimizer checks. Keep the board clock and full training claims separate from simulation. |
| Provision and compare | [AWS runner](../scripts/aws_fpga_f2_runner.py), [RunPod manager](../scripts/runpod_manager.py), [campaign scripts](../scripts), [containers](../runpod) | Reuse preflight, watchdog, cleanup and result collation. Verify budget and mode before running. The R1 CUDA timer keeps the two cached decisions on device. The older chat generation path includes tokenization and a different stopping rule. |

## Other reusable families

- **Trees and compilation.** [Python core](../eml) includes tree, tree_n, canonical, godel, registry, enumerate, circuit, apply, real_arithmetic, math_ir, compiler_pipeline, hardware_codegen, transformer and vocab. [Rust](../eml-core-rs/src) includes DAG, enumeration, exact evaluation, GPU, continuous training and command binaries. [Generated kernels](../generated_hw) are outputs. Search for their generator before editing them.
- **Search and proof.** [Discovery pipeline](../eml/discovery_pipeline.py), gpu_search, gpu_async_miner, mitm, inverse_search, rankers, diffusion and law_proposer produce candidates. Use exact_eval, strict_verify, certify_*, lean_verify, [Lean](../lean/EML), [ledger](../eml/ledger.py) and [trust policy](../TRUST_BOUNDARY.md) for evidence. registry.db indexes trees. The [atlas](../eml/atlas_server.py) and [dashboard](../dashboard) expose results. None of those catalogs indexes executable tools.
- **Experiments.** [Numbered programs and runners](../experiments) include continuous LM, JEPA/MPC, graphics, LNS, geometry, identity discovery, physics, argon, integrators, bilinear kernels and quantum circuits. Search the index for corresponding exp, run_exp, killtest, benchmark and collate names. Reuse associated summaries, conjectures, laws, map_elites_laws, function_proofs, proofs, math_benchmarks, constant_discoveries, pi_discoveries and quantum artifacts.
- **Language and vision.** [Scaling experiments](../experiments/eml_lm_scaling) also include attention parity, context, memory, adaptive depth, cached decode, transfer, compression and chat. [JEPA](../experiments/jepa_2_0) includes backbone loading, panoramic rendering, geometry, ray alignment, transfer, photo lane replay and projection. [Infinity algebra](../infinity_algebra) contains lifted branches, spectroscopy, tree search, balls, Lean and a sphere viewer. [Universal tokens](../universal_tokenization) contains synthetic scenes, alignment controls, packing and checkpoint probes.
- **Products.** [Product guide](../EML-based%20Products/README.md) and [verification runner](../EML-based%20Products/verify_all_products.py) cover certification, debate, bilinear kernels, FHE/ZK, integrators, phototherapy, QEC, quantization, quantum circuits, safety, syzygies and analog implementations. Check product-local tests and dependencies. The [root pytest configuration](../pyproject.toml) targets [tests](../tests) and excludes several subtrees.
- **Other checkouts.** Check `git worktree list` before porting. The feature/emlc-gate-jump worktree has gate_jump and its experiments. The polly branches include law soundness, Lean CI, claim wording and a bilinear overflow fix. These changes need independent review before assuming main contains them.

## Maintain the index

1. For a new execution path or important result, add or update a row in [TOOL_ROUTES.tsv](TOOL_ROUTES.tsv). Use a unique route name and separate multiple repository-relative paths with a vertical bar. Give aliases in user vocabulary, backend, evidence status, implementation, checks, evidence and a concrete limitation. Fill feedback_loop, output, consumer and opportunity. Use closed only when the returned output changes a subsequent iteration in the named workflow. Link the exact report. Keep simulation, physical results and superseded runs distinct.
2. Run `python3 scripts/tool_index.py --write`. Review the diff for machine-local files before sharing. Keep source edits, route changes and the regenerated TSV together. Run `python3 scripts/tool_index.py --check` and `python3 -m unittest discover -s tests -p test_tool_index.py`. The [discovery workflow](../.github/workflows/tool-index.yml) runs both checks independently of the compute suites.
3. A broken route fails validation and regeneration. Read queries warn and skip incomplete groups. An entirely absent optional study is skipped. The optional keys are r1-local, r1-board, alignment and infinity. Update the allowlist when those studies become mandatory.

## Index scope

The live scan covers tracked and nonignored untracked files returned by Git plus [explicit ignored local sources](tool_local_paths.txt) in two experiment areas. It skips symlinks and absent paths. The first five TSV columns preserve the original format. The workspace, workspace-local and ignored-local scopes describe tracked, untracked and allowlisted ignored files at generation time. Live queries recheck availability. Other worktrees, binary weights and dependencies require separate inspection.

Source rows contain selected declarations, first Python docstring lines and a SHA-256 cache key. A changed hash triggers fresh extraction. The check validates searchable metadata, paths and route integrity. It allows body-only edits when search metadata stays identical. Evidence and document rows index paths and route associations, without copying report bodies. Missing links do not imply that no tests exist. Status is a curated description of a route, never a newly measured verdict.

Static tracing covers common Python imports, Lean imports, selected Python-to-Rust bindings and possible unambiguous RTL instances. It cannot fully resolve dynamic imports, scopes, macros, build variants, shell invocations or actual device selection. Inspect source lines and run appropriate checks before making a claim. For multi-word paths quote the full path.
