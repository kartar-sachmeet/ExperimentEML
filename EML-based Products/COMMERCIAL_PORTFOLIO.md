# EML research and commercial opportunities

[Start a commercial assessment](START_HERE.md) · [Package catalog](README.md) · [Repository guide](../START_HERE.md)

**Kartar AI Labs · Research and product review · 19 December 2026**

**Recommendation** — Start with a paid numerical audit for teams shipping optimized math kernels. Use the integrators as a second pilot if a simulation partner supplies a real workload. Keep arithmetic IP as the longer-term hardware bet. Give the graphics renderer a short, independent benchmark before committing a product team.

The project has something useful to sell before fabricating a chip. We can take a customer's proposed optimization, specify where it must work, check its numerical behavior, and return a reproducible comparison. Even a rejected optimization can save engineering time if the report shows precisely why it fails.

This assessment uses saved ExperimentEML results and the hardware campaign records. The commercial rankings are judgments about how cheaply we can test a buyer's problem. Customer demand, pricing, competitive differentiation and patentability remain open.

## 1. What to sell first

| Priority | Likely buyer | First deliverable | Evidence that would justify more investment |
|---|---|---|---|
| 1 · Numerical verification | ML compiler, inference runtime or math library lead | One kernel audit with explicit error budget, counterexamples or bounds, and a CI regression test | An external team uses the report to accept or reject a real change and pays for another audit |
| 2 · Scientific integration | Simulation software team or computational science lab | A drop-in solver comparison on one expensive workload | Lower wall time at equal accuracy, including all derivative evaluations and setup |
| 3 · Hardware IP | FPGA team short of DSP blocks or an ASIC design group | Synthesizable arithmetic block, testbench, conversion tools and matched resource report | A customer fits a previously blocked design or improves energy per useful result at matched quality |
| 4 · Graphics | Gaussian visualization or scientific imaging team | A preview renderer with adjustable error tolerance and a reproducible benchmark | Faster end-to-end rendering than the partner's current engine at equal quality and memory limits |

## 2. The verifier and compiler

**What works.** EML Certify can bound the error of supported mathematical approximations over a specified input interval. It also offers exhaustive checks over supported FP16 and BF16 inputs. The saved 256-bit Arb result bounds the maximum absolute error of tanh-based GELU versus exact GELU on [−6, 6] between 0.00047324 and 0.00048027. That upper bound clears a 0.0005 budget for the expression tested. A budget of 0.00045 would fail.

**Why the buyer cares.** A team replacing a slow activation function needs a release decision. Sampling may miss a narrow error spike. Give the team one of three outcomes — certified within the stated model, a reproducible violation, or unresolved. Record precision, input domain, constants, rounding assumptions, target hardware and build version.

**Three different guarantees.** Lean checks selected rewrite identities and their domains. Arb bounds numerical error under specified assumptions. Runtime tests compare the actual compiled kernel against a reference. A proof at one level does not automatically cover the others. The opt-in compiler pass can reject an unverified rule before it changes a shared computation.

**The main commercial risk.** The frozen Phase 0 bug-finding study admitted only 3 of 35 candidate bug/fix pairs and 1 of 34 controls. The protocol required 10 and 5 respectively. It stopped before scoring. We cannot claim superior bug detection or a known false-positive rate. Keep that result intact and preregister a new evaluation on independently curated examples.

**[Worked pilot](eml-certify/PILOT.md).** Hard sigmoid was faster on the tested CPU but exceeded the proposed 0.05 absolute error budget. Tanh GELU cleared 0.0005 but ran slower. Keep both original kernels. The CLI distinguishes a counterexample from an unresolved bound.

**First paid engagement.** Ask a customer for one high-cost kernel, its current implementation, an optimized alternative and an acceptable error budget. Deliver a report, a minimal failing input where available, a runtime benchmark and a CI check. Start with a fixed-scope service. Consider a recurring CI license after repeat use across releases.

Evidence in the repository — `EML-based Products/eml-certify/certification_report.json`, `PHASE0_CURATOR_INSUFFICIENT_EVIDENCE_REPORT.md` in the same directory, `docs/research/VERIFIED_REWRITES.md`, `eml/lean_verify.py` and `TRUST_BOUNDARY.md`.

## 3. Graphics — what the speedups mean

The tiled renderer casts rays through a scene of 32 Gaussian primitives. It can reduce precision or spend less work on primitives expected to contribute little to a pixel. Those are two separate experiments.

| Experiment | Observed result | Interpretation |
|---|---|---|
| RTX 4090, 256 × 256, five candidates per ray | 402.53 ms FP64 to 49.01 ms FP32 with native special functions, 8.21× speedup, 108.17 dB PSNR | Strong precision optimization within our CUDA renderer. Both images used the same candidate limit |
| RTX 4090, 1080p | 1.362 seconds per frame, about 0.73 fps | Offline or preview territory. No real-time demonstration |
| Radeon Vulkan, 64 × 64, fixed cap 5 | 4.92× median paired speedup over cap 32, mean RGBA error 0.01863 | Fastest tested setting with visible-error risk |
| Same Radeon setup, fixed cap 12 | 2.46× speedup, mean error 0.00130 | Better average image fidelity |
| Radeon adaptive tolerance 0.01, two views | 145 and 148 ms versus 237 and 231 ms at cap 32. Worst channel errors 0.0097 and 0.0093 | Promising control over isolated errors in these views |

A separate small run took 411.91 ms with five candidates versus 258.17 ms for the full scene. Candidate selection and packing can erase the savings. The 8.21× result does not establish a lead over another renderer, dedicated ray tracing hardware or a production Gaussian splatting pipeline.

**Product test.** Start with a quality-controlled preview plug-in. Choose a reference that renders the same primitive model. Test multiple unseen scenes, increasing primitive counts beyond 32, moving cameras and 1080p output. Measure total frame time including setup and transfer, p95 latency, peak memory, image error and temporal flicker. Stop the standalone engine effort if the advantage disappears at comparable quality. The adaptive selection method could still be useful as an optimization inside another renderer.

Evidence — `docs/EML_BENCHMARKS.md`, `experiments/runpod_results/rtx-1080p/exp3_continuous_rtx_tiled_summary.json`, `experiments/graphics_results/radeon_adaptive.jsonl` and the paired Radeon JSON reports.

## 4. The complete 12-package portfolio

The renderer sits outside the 12 directories in `EML-based Products/`. Each row references the corresponding package README and its benchmark or audit records. The categories describe the next action I recommend.

| Package | Evidence and limits | Commercial decision |
|---|---|---|
| eml-certify | Bounded approximation checks and CI tooling. External bug-finding evaluation inconclusive | Sell a scoped numerical audit first |
| eml-integrators | At step 0.25, EML-5S had about 8.8× lower error than Suzuki-4 on an eight-qubit Ising example. Both used five stages. This is an accuracy ratio | Pilot one simulation or sampling workload. Compare time to target error or effective samples per second |
| eml-fast-bilinear | Lean-checked identities and generated implementations. Quaternion multiplication uses 8 multiplies instead of 16. Extra additions and memory movement still cost time | Bundle with compiler and hardware IP. Benchmark complete customer kernels |
| eml-safety-foundry | Checked formulas for three normalized engineering models with explicit input boxes | Offer the evidence-generation workflow with Certify. No deployment or system safety claim |
| eml-syzygy-sensor | Symbolic cancellation of modeled nuisance terms and simulated sensor cases | Seek an industrial ultrasound partner with raw, labeled measurements. Test drift, noise and near-zero denominators |
| eml-quant | Pricing kernels, numerical certificates and synthetic selection controls | Offer independent numerical checks for an existing pricing library. No demonstrated live trading edge |
| eml-qec-scheduler | Surface-code scheduling and distance checks using Stim and simulated decoding | Research collaboration with a quantum hardware lab. Require an independent device error model |
| eml-quantum-circuits | Small-instance query results and routed OpenQASM examples | Publish as research tooling. Measure state preparation and total circuit cost before a product claim |
| eml-fhe-zk-accelerator | Arithmetic prototypes and constraint-count studies. The package records material audit corrections | Partner-led evaluation only. Require independent correctness review and end-to-end workload measurements |
| eml-translinear-analog | Device-model solver and netlist generator. Direct one-cell-per-gate implementation lost to digital on all four comparisons | Pause hardware spending. Keep the simulator for design screening |
| eml-matter-phototherapy | Reduced alloy and light-treatment models with numerical simulation checks | Separate the domains. Seek experimental materials data. Keep the treatment model strictly exploratory |
| eml-debate-ensemble | Constructed examples show value from independent falsification checks when agents share an error | Use internally to review generated formulas. Measure blinded error detection and review cost before selling |

### Other research outside the catalog

- **Robot planning.** Fifty simulated trials reached the goal without collision across five conditions, reusing ten seeds. Independent environments and physical trials are the next evidence needed.
- **Panoramic retrieval.** On 24 held-out photographs the reported 0.58° lead over dense retrieval was inconclusive. Keep as a research benchmark.
- **Native EML language models.** We have an experimental 100M checkpoint. In a separate 25,056-parameter learning-rate pilot, scheduled EML validation loss was 2.5126 versus 2.4257 for the scheduled Transformer. Keep this separate from the pretrained DeepSeek arithmetic results.

Evidence — `docs/EML_BENCHMARKS.md`, `experiments/jepa_2_0/PHOTO_AND_FPGA.md` and `experiments/runpod_results/jepa-mpc-v2/`.

## 5. Hardware and inference — what we demonstrated

A conventional neural network repeatedly multiplies weights by activations and sums the results. In a signed logarithmic representation, multiplying nonzero magnitudes becomes addition of their logarithms. The hardware must still handle signs, zero, conversions, accumulation, storage and movement. The research contribution to evaluate is the implementation of those steps across an existing transformer, its memory system and its hardware verification.

### Software and model fidelity

| Experiment | Result | Boundary |
|---|---|---|
| DeepSeek-R1-Distill-Qwen-1.5B, 1.777 billion parameters | Signed-log and dense CPU inference agreed on 1,113 of 1,113 greedy decisions across three chats and six short completions. Maximum chat logit difference was 1.52 × 10⁻¹¹ | Agreement on this test set preserves the model's mistakes too |
| Fixed-point CPU | 12 of 12 choices matched dense. Maximum logit gap 0.000641 | Shorter comparison than the floating-point run |
| RTL-assisted arithmetic | 394 projection calls, 1,594,112 rows and 3,087,138,816 product terms checked across two positions | Exact against the integer reference for the tested operations |
| Software performance | Five-token prompt took 8.106 s signed-log versus 0.606 s dense on CPU. Radeon decoder training medians were 115.00 ms versus 79.74 ms for the best paired tiled variants | Existing CPU and GPU results favor conventional arithmetic |

### FPGA resources and physical evidence

In the matched 32-lane Qwen comparison, EML used zero DSP blocks against 32 conventional DSP blocks. It used 70,263 LUTs versus 52,119 and 32 additional block RAMs. Simulated cycles differed by about 0.06%. A plausible buyer has a device with scarce DSP capacity and spare logic and memory. Measure the entire design against what already fits on that device.

The older 50 MHz AWS F2 design ran three times on a physical board. The arithmetic self-check passed each time. All three runs also flagged a denied command and failed acceptance. Two decisions took about 11.37 seconds. The RTX 4090 comparison was about 217.5× faster than that older diagnostic run.

### Direct32 architecture progress

The design now uses 32 HBM interfaces, 16 compute banks and 512 parallel lanes. Vectorized activation processing, shared attention, pipelined SwiGLU, data reuse and independent readers all contribute to the improvement.

| Two-decision replay | Simulated clocks |
|---|---:|
| Original serialized traffic generator | 289,941,078 |
| Buffered and short executor | 183,779,330 |
| HBM32 with four readers | 104,835,546 |
| Direct32 scalar | 61,055,009 |
| Direct32 vector | 32,267,087 |
| Registered drain | 32,279,433 |
| Latest timing revision | 32,280,561 |

The latest traffic-generator replay uses roughly one ninth of the original modeled cycles. This compares generations of our design with several simultaneous changes. The full system replay took 30,710,089 clocks. Both runs matched the 32 expected port counters totaling 169,027,168 weight beats. All 56 layer evaluations and both logits vectors matched the integer reference. Tokens were 692 and 151649. Both injected faults were rejected.

At 100 MHz the latest traffic-generator count corresponds to 0.323 seconds for two decisions, about 6.2 decisions per second under the modeled conditions. This is a projection for a short replay. Sustained decode throughput, board bandwidth and energy remain unmeasured for Direct32.

**Physical implementation status as of the 19 December review.** The recovered drain build routed all 1,054,938 routable nets. Setup missed by 1.864 ns on the 100 MHz core and 0.543 ns on the separate 250 MHz main clock. The HBM clock had +0.002 ns internal setup margin. There were 26 critical clock-domain crossing findings to review. The revised SwiGLU block reduced generic logic depth from 70 to 19 and estimated logic cells from 2,394 to 1,854. The revised build passed native simulation, control simulation and synthesis. Placement was underway at the last check. Board release remains on hold pending routed timing, clock-domain review and clean functional acceptance.

Evidence — `docs/research/DEEPSEEK_R1.md`, `R1_BENCHMARK.md`, `R1_SOFTWARE.md`, `QWEN_REUSE.md`, `R1_CLOUD.md` and `R1_DIRECT32.md` in the same directory. Recovered Vivado build ID `2026_12_18-145539`. Revised build ID `2026_12_19-101811`.

## 6. Custom silicon — the economic question

Dedicated silicon lets us decide how much arithmetic circuitry to include. The clearest result is lower mapped cell area. The savings shrink once storage and control are included.

| Nangate45 comparison | Log8 | INT8 | BF16 |
|---|---:|---:|---:|
| Pipelined arithmetic lane, µm² | 722.7 | 937.7 | 1,135.0 |
| Estimated lane delay, ps | 991 | 998 | 1,314 |
| Direct 256-row array, mapped mm² | 0.519 | 0.570 | 0.891 |

Log8 saved 22.9% against INT8 for the isolated pipelined lane and 9.0% for the direct array. Against BF16 the direct array saved 41.8%. These are library cell-area comparisons. They do not establish equal model quality or the area of a complete chip.

The 256-row Log8 array completed detailed routing and extraction at a typical 200 MHz reference corner. Setup was +1.3623 ns, hold +0.0575 ns, routed cell area 0.532 mm² and estimated vectorless power 284.53 mW. Router and antenna violations were zero. **49 maximum-capacitance violations remain.** This is a physical design experiment, with no fabricated-chip measurement.

On a smaller, separate compute tile, activity-based estimates gave Log8 120.00 versus INT8 124.19 pJ per reduction with four uses per load, and 168.00 versus 170.48 pJ with constant reloads. The savings were 3.38% and 1.46%. A vectorless estimate favored INT8 by 4.5% in power. That reversal is a reason to measure realistic workloads including memory movement.

**The missing link** is accuracy and cost at the same numerical format. The R1 inference implementation used a 14-bit weight encoding. The Log8 silicon experiments used an 8-bit representation. We cannot combine the accuracy of the former with the area of the latter into a single product claim.

Evidence — `docs/research/R1_LOCAL.md`, `R1_TILE.md`, `R1_ARRAY.md` and the completed 19 December OpenROAD rerun `20261218-rebuild`, including `extract.log`, `extract.limits`, `route.log` and `annotation.rpt`. The rerun supersedes the earlier truncated extraction for this array.

## 7. Research and commercial plan

**Research.** The strongest paper would trace signed-log inference from a pretrained model through numerical bounds, exact integer replay, matched conventional hardware and physical measurement. A second paper could examine the trade-off between area, energy and quality as a lane becomes an integrated array. The negative CPU, GPU and analog findings are useful controls. Establish novelty with a prior-art review before making priority claims.

**Commercial routes.** Start with engineering fees for kernel audits and solver evaluations. If a customer repeatedly uses the resulting checks, test a CI license. For hardware, pursue an evaluation kit and paid design integration before considering IP royalties. An edge accelerator would also need a memory architecture that works under the customer's cost and power constraints. Defer manufacturing investment.

### Proposed next 90 days

1. **Days 1–30.** Obtain three outside kernels and one real simulation workload. Run an independent graphics comparison. Finish timing and CDC review, resolve the array capacitance issues and specify an equal-quality silicon benchmark.
2. **Days 31–60.** Deliver one customer-owned kernel audit. Compare time to target accuracy for integrators. Test Log8 on pretrained workloads and compare Log8, EML, INT8 and BF16 using matched memory, conversion and physical constraints.
3. **Days 61–90.** Ask for a paid renewal or second kernel. Package the strongest verified optimization as an evaluation kit. Decide which projects to publish, license, pursue with a research partner or pause.

**Proposed internal hardware targets.** For a general accelerator, investigate less than 1% relative quality degradation on agreed metrics, 20–30% complete accelerator area savings versus INT8, at least 25% less energy at equal throughput, or 1.3× throughput per mm². Test at least three model families. These are proposed decision criteria. A specific FPGA customer might instead pay for fitting a design within an existing DSP budget.

**Decision rule.** Continue the project that changes a real customer's engineering decision. For verification, look for a release blocked or approved on credible evidence. For graphics or solvers, look for lower cost at equal output quality. For chips, look for a reproducible system-level advantage on the target workload.

Related Notion context — [What is Kartar?](https://app.notion.com/p/03c6ce34a4f5823b9b3881f48e368a8b). Source paths refer to the ExperimentEML working tree and saved campaign records. This review proposes priorities and records evidence available on the review date. It does not establish validated demand or independent replication.

