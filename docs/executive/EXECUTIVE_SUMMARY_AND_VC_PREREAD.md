# ExperimentEML · Executive Summary and Investor Pre-Read

**Kartar AI Labs · 24 December 2026 · For technical seed and Series A investors in deep tech and AI infrastructure**

Every number below is copied from a file in this repository and carries the grade it actually has. The sources are linked in the [numbers sheet](#question-5--do-you-know-the-numbers-by-heart) and follow the rules in [TRUST_BOUNDARY.md](../../TRUST_BOUNDARY.md). Where a result is modeled, pre-layout, simulated or single-run, the text says so. A wrong number found in diligence costs more than any rounding up would gain, so nothing here is rounded up. Hardware context figures marked *(vendor spec)* come from public AMD and NVIDIA specifications.

---

## Pre-read · the two-minute version

**The thesis.** Most of the energy in LLM inference goes into moving and multiplying weights. In a signed logarithmic format, multiplying two nonzero magnitudes becomes adding two small integers. We built that arithmetic (Log8) from a single-operator mathematics project (EML, `exp(a) − Log(b)`) through Lean 4 proofs, bit-exact RTL, an FPGA board run and SKY130 layouts. We also built the verification tooling, and that tooling is the product we can sell today. **This round funds the path to real silicon**; the tooling runs alongside as a self-funding wedge.

**Where each result stands.**

| What | Result | Grade |
|---|---|---|
| **Physical silicon (FPGA)** | AWS F2 `f2.6xlarge` (VU47P with HBM2), Combo 1 clean-CDC image `agfi-0d3124de1dfde29ed` (22 December). DeepSeek-R1-Distill-Qwen-1.5B two-decision fixture: **3/3 fresh-reload runs passed** with status `0x2f`, exact tokens `692 151649` and exact `96,672,352` weight beats on all 32 HBM ports. Median **244.411 ms** launch to done. **0 DSPs** in the inference core, 236,992 LUTs (18.18% of the device), **10 W** average on the Vccint rail. **0 CDC and 0 clock findings in R1 scope.** On 24 December, B=2 dual-context URAM288 (`a131c9c`) cut RAMB36 `6.13×` (`1,477 → 241`, `11.95%`) and closed global timing (`WNS +0.038 ns`, `WHS +0.006 ns`, `0` R1 DSPs, `0` R1 CDCs); physical `f2.6xlarge` B=2 runs are in progress | Physical measurement (B=1) · Vendor routed report (B=2) |
| **Formal proofs** | **167+** Lean 4 modules, **5,262+** user-facing declarations, **0** axiom violations, `sorry = 0` in a build-derived audit (plus compiled `EML.Covering` two-sorted universal-covering semantics; `668/675` = `98.96%` non-global laws probe-lifted offline, erratum `E-007`). About 72% are machine-generated rewrite identities. All **13** bilinear kernel identities have sorry-free theorems in `lean/EML/BilinearKernels.lean` | `PROVED_LEAN4` |
| **LLM fidelity (1.5B + 7B/8B held-out & fresh)** | **1.5B/360M/410M (CPU, 24,576 targets):** DeepSeek center8+k2 added `+0.019492` nats/token over BF16 vs `+0.137449` for full INT8 (**7.05×** closer; `2,556–2,561` correct next tokens vs BF16's `2,556` and INT8's `2,443`). **7B/8B (`HELDOUT_REAL`, H100):** 1-byte `Log8-LoRA` (`k2=0%`, `0` muls) cleared Gate T1-2 (`PASS`: Qwen2.5-7B `+0.003061`, Holm `+0.017386`) and on brand-new `fresh_untouched_48` scored Qwen `+0.003265` (**25.1×** < `SmoothQuant-INT8`) and Llama-3.1-8B `+0.004738` (**2.84×** < `FP8-E4M3`; zero-shot `Log8-center8` tied/beat `FP8-E4M3` with `0` muls). *(`Log8-LoRA` is compared against un-tuned `BF16`; until a matched `BF16+LoRA` control runs on fresh data, part of its gain may come from extra calibration training.)* On 50 untouched GSM8K problems, Llama `SmoothLog8` scored **`34/50` (`68.0%`)** vs `BF16` `33/50` and `FP8-E4M3` `27/50` (Qwen GSM8K preservation untested due to broken `7/50` BF16 ref) | `HELDOUT_REAL` GPU eval & CPU eval |
| **Submitted CMOS silicon (Tiny Tapeout)** | **Submitted on Tiny Tapeout IHP 27a** (`tt_um_kartar_r1_log8`, `ihp-sg13cmos5l`, `130 nm`, `202 × 155 µm`): official GitHub Actions 100% green at **`50 MHz`** (`+5.121 ns` setup, `67.2 MHz` ceiling, `0.460 mW`, `~217 GOPS/W`, **`0 $mul`**, `gl_test` PASS, **`10/10` KLayout DRC**). SKY130 package (`tt_um_r1_log8_reuse`, `25 MHz`) also passed official CI (`19/19` precheck, `0.264 mW`, `0 $mul`) | Official shuttle CI · Submitted (awaiting fabrication) |
| **Post-route R2 + R3 45 nm silicon** | **R2 `64×4` + `16 × 4 KiB` SRAM P&R (Nangate45):** routed on `1.5376 mm²` with **`0` DRC**, **`0` antenna**, **`159.19 MHz`** extracted `Fmax` (`1` residual max-cap down from `28` pre-ECO), `76.908 mW` issue power, `19.078 mJ/token` w/ 45 nm LP SRAM (`17.3382 mJ/token` analytic 1-byte `center8` at B=4: **−3.23% vs INT8**, **−47.67% vs BF16**). **R3 generalized Complex/Real `Sheet \| Flat` PE (`pe_r3_unified.sv`):** routed at **`370.76 MHz`**, `0` muls, `0` DRC, **`1.487×` smaller area** (`2,080.92` vs `3,094.38 µm²`) & **`1.404×` lower Complex-MAC energy** than 4-mul `INT8×2`, with kill-tests passed on Complex SSMs, FNO turbulence, `-62 dB` radar, Beer–Lambert volumetrics (`8b R3` beats `16b FP16` `2.17×`) & thin-film optics | Post-route SPEF+VCD P&R · Analytic model |
| **Multi-chip (R2 fabric)** | Llama 3 70B on 8 chips: **27.45 tokens/s** at **844.50 mJ/token**, 45.29% below BF16 and 1.60% below an INT8/FP8 proxy, but slower than both (INT8 30.70, BF16 29.20 tokens/s). DeepSeek-V3 671B fits in at least **10 chips** (INT8 9, BF16 18). At 64 chips it is 11.41% below INT8/FP8 and 29.75% below BF16. Sharded Q10 arithmetic matched on **18,432** real DeepSeek outputs at TP = 2, 4 and 8, with **0 differing bits** | Analytic multi-chip model; software bit-exact check |

**What we killed.** Standalone 2D Gaussian preview renderer (`GRAPHICS_KILLTEST.md`) and 1080p triangle rasterization / Z-buffer (`R3_GRAPHICS_WAVE_OPTICS_KILLTEST.md`: `85.97%` cracked pixels — geometry stays `FP32`). Log8 array v2 cutoff PE (`+1.653%` energy vs INT8 on real DeepSeek). Direct one-cell-per-gate translinear analog. Strict `≥ 2.0× vs INT8×2` R3-1 PE area/energy gate (`CONDITIONAL`: real routed silicon delivered `1.487×` area / `1.404×` energy due to shared register/accumulator floor). Phase 0 bug-finding study (`3/35` admitted). Errata `E-001` to `E-007` are public in [ERRATA.md](../../ERRATA.md).

**What this round funds us to show next.** Bench measurement of returned IHP 27a silicon and a same-die paired Log8/INT8 test chip. Sustained board energy per token on AWS F2 (B=2 physical run in progress; B=4 next). Commercial low-leakage foundry SRAM compilation and MPW fabrication of the R2/R3 tile. Held-out 70B & AWQ validation. Certify, our self-funding wedge, runs alongside. The B=1 FPGA board run is still **4.68× slower** than an RTX 4090 on the same fixture (100 MHz 16 nm FPGA using 18.18% of LUTs and 0 DSPs vs ~2.5 GHz 4 nm-class 450 W GPU *(vendor spec)*, ~25× clock gap). The bet is energy and bandwidth per useful token in our own silicon, not raw latency on hardware we didn't design.

---

## What it means for you

**For a deep-tech or AI-infrastructure investor.** Two businesses share one evidence pipeline:

1. **A services wedge we can sell now.** *EML Certify* gives a fixed-scope precision and ULP audit of a customer's kernel change (proposed price USD 4,000, to be validated by the first deposits). The outcome is GO, NO-GO with a reproducible counterexample, or UNRESOLVED, plus a CI gate. It is self-funding and produces early revenue and design-partner relationships in parallel with the silicon work.
2. **A silicon and IP option.** A multiplier-free Log8 datapath that has already run a real transformer bit-exactly on a physical FPGA with zero DSPs, and has modeled system energy 45.46% below BF16-input Q14 at batch 4 with the pipelined drain, still 0.85% above INT8. The equal-quality question is open: no configuration has yet met a +0.02 nats/token budget at its 95% upper bound. That is the risk this round pays to retire, together with first fabricated CMOS, board energy per token and an R2 MPW test chip.

**For AI-infrastructure leaders.** If your inference fleet is limited by memory bandwidth or energy, one-byte Log8 weights halve weight bytes against BF16. The R2 model counts 417,146,880 off-chip bytes per token for center8 against 832,370,688 for BF16. On all three model families the combined mode is closer to BF16 than full INT8 (7.05× on DeepSeek), and the arithmetic is reproducible bit for bit against an integer reference. What we need from you is a workload and a quality budget.

**For hyperscalers and FPGA fleets.** The F2 result shows a transformer decode path that uses no DSP blocks. Where DSPs are the scarce resource, that is capacity you didn't have. In the matched 32-lane Qwen comparison, EML used 0 DSPs against 32 conventional ones, at the cost of 70,263 LUTs against 52,119.

---

## Question 1 · "Why you?" (Do you actually know your shit?)

The evidence is a chain of artifacts across five layers of the stack, each checked against the layer below it.

**Mathematics and proof.**
- 167 Lean 4 modules imported by `lean/EML.lean`. The audit in `lean/scripts/AxiomAudit.lean` reports 5,262 user-facing declarations (4,793 theorems, 469 definitions), 0 axiom violations and `sorry = 0`. Only `propext`, `Classical.choice` and `Quot.sound` are permitted. About 72% are machine-generated rewrite identities, and we say so.
- All 13 bilinear kernel identities (for example 3D Clifford product 64 → 21 multiplies, quaternion product 16 → 8, 335 → 197 products in total) have sorry-free theorems over any commutative ring (commit `3954548`, 21 December). Most of these schemes are classical (Laderman, Winograd, Strassen-type). The work is in proof, code generation and the ZK and RTL ports, and we don't claim the algorithms as new.

**Model fidelity, including a diagnosed failure.**
- In the four-opening pilot, moving attention into one-byte Log8 cost DeepSeek **+0.50774 nats/token**. We traced the loss to the encoding of post-RoPE keys in the QKᵀ product. Two corrections fixed most of it: subtract a fixed per-sequence reference key after RoPE (center8), and encode a second Log8 correction byte for K (k2).
- On 64 documents, DeepSeek center8+k2 measured +0.019492 nats/token over BF16 at Q20, against +0.137449 for full INT8: **7.05× closer to BF16**. With 8-bit residuals, +0.011251 [0.001069, 0.021009]: **12.2× closer**.
- In plain English (correct next tokens out of 8,192): DeepSeek center8+k2 gets 2,556 (Q20) or 2,561 (8 residual bits) right against BF16's 2,556 and INT8's 2,443, at +2.0% or +1.1% perplexity against INT8's +14.7%. Pythia at 10 residual bits gets 3,227 against BF16's 3,216 (+3.0% perplexity, INT8 +17.3%). SmolLM2 at 10 residual bits gets 3,562 against 3,607, 0.55 points behind (+7.2% perplexity, INT8 +14.6%). Residual settings were picked from a sweep on the same corpus.
- The gain varies by model. SmolLM2 was 1.78× closer and Pythia 5.17×. Our hypothesis, untested: a 360M model has tighter, less redundant activations, while 7B–70B models carry sharper heavy-tailed outliers where log spacing should help more. Log8-aware QAT is untapped upside. The 95% upper endpoint stayed above the +0.02 budget in every case, and selection and evaluation used the same corpus. We disclose that as statistical hygiene, and the next gate is a fresh, pre-registered 7B+ benchmark.
- INT8 scored over twice as many targets per second on CPU. x86 has native INT8 SIMD and no Log8 instructions, so our runs emulate Log8 in software (interpretation). In synthesis the Log8 cluster is 1.20× smaller and draws 1.21× less issue power than INT8.

**RTL and FPGA.**
- Direct32 Log8 v2 cut simulated two-decision system clocks from 30,725,720 to 12,781,179 (2.404×) at unchanged traffic. It matched all 56 layer hashes and both 151,936-entry logit hashes against an independent integer reference.
- On the physical F2 Combo 1 build (22 December): routed WNS +0.042 ns, WHS +0.010 ns and WPWS 0.000 ns over 643,598 nets with 0 failing endpoints, 100 MHz core setup slack **+0.848 ns** (worst R1 path +1.264 ns, up from +0.017 ns in the 21 December Baseline 1), all 10,785 FIFO payload endpoints positive (worst +0.504 ns), 0 R1 DSPs, 3/3 runs passed. The median of 244.411 ms is +2.70% over Baseline 1 (237.985 ms), inside the pre-registered 244–246 ms expectation for two added pipeline registers, and 46.52× faster than our own earlier 50 MHz F2 diagnostic (11,371 ms), which ran three times but failed acceptance on a denied command.
- **Signoff.** The R1 core cleared all four design blockers, and **`r1_scope` is completely clean**: `critical_cdc = 0`, with 0 unclocked pins, 0 constant clocks and 0 unconstrained internal endpoints. Shared-capture reset guards removed all 8 R1 `CDC-11` fanout warnings that Baseline 1 carried. The fail-closed signoff script still returns `verdict = FAIL`, solely on `aws_shell_scope`, because it also audits Amazon's encrypted shell and never auto-waives vendor IP: 26 critical CDC findings, 35 `no_clock` pins and 883 unconstrained internal endpoints (overlapping 883 constant-clock exclusions). We publish the counter, not a cleaned-up version. On our own silicon there is no AWS shell.

**ASIC.**
- The SKY130 Tiny Tapeout-format 1×1 tile has zero violations in local LVS and expanded flat and hierarchical DRC, and positive slack at 25 MHz on tt_025C_1v80 (+24.5670 ns setup), ss_100C_1v60 (+12.5320 ns) and ff_n40C_1v95 (+29.2278 ns).
- The [shuttle package](../research/TT_SKY130_SUBMISSION.md) passed `tt-support-tools` (`a329b99`) `--check-docs` and `--create-user-config`. Yosys found zero `$mul` cells and cocotb 2.1 passed the 60-edge protocol test. In pin-level Icarus runs, a seed-730 tiny LLM matched all 64 logits, with greedy IDs 6, 4, 1, 2. A DeepSeek `model.layers.0.self_attn.q_proj` slice (8 rows × 128 columns) had 0 differing output bits.
- The local decks omit some foundry rules. Official hardening and precheck have not run. The 25 MHz local timing does not certify the template's 20 ns constraint. Nothing has been pushed, purchased or fabricated.

**Systems economics.**
- The v1 R2 64×4 tile model found that idle logic alone cost **2.411222 mJ/token** for k2, because the scalar vector drain serialized behind the tile. That is why v1 k2 cost 3.26% more energy than INT8 while center8 saved 4.24%.
- The [v2 pipelined drain](../research/R2_SILICON_ARCHITECTURE.md#v2-pipelined-drain--22-december-2026) cut modeled idle leakage to **0.325366 mJ/token (−86.51%)** and raised k2 throughput 4.42× (1.763 to 7.794 tokens/s). At B=4 on HBM2, center8+k2 now sits 0.85% above INT8 and 45.46% below BF16 (1.83× less), and at B=1 it beats both (1.02× vs INT8, 1.90× vs BF16). One-byte center8 beats both at B=4 (1.03× and 1.91×). This is pre-layout and zero-delay. The next priorities are routing it with SRAM macros and measuring idle power.
- The [multi-chip model](../research/R2_MULTI_CHIP_FABRIC.md) has zero inter-tile partial sums, Q10 ring/tree AllReduce for TP and 1-byte Log8 PP and EP payloads. Llama 3 70B on eight chips reaches 27.45 tokens/s at 844.50 mJ/token. It is 45.29% below BF16 but slower than INT8 (30.70 tokens/s). Partition invariance of the proposed Q10 arithmetic held on 18,432 real outputs, with 0 differing bits at TP = 2, 4 and 8.

**Kill discipline.** We stopped work that failed its own test: graphics, the v2 cutoff PE, translinear analog, and the EML-4S "21.9% fewer forces" claim (erratum E-006, a step-grid artifact).

## Question 2 · "Are you ready to sail the seven seas and won't quit?"

**Velocity.** 198 commits since 19 April 2026, 143 of them in December and 99 since 15 December (merges included, as of commit `8ec5a33`). In the last week of December alone, the FPGA path went from routed-but-failing timing to a passing physical board run. Over the same period came the R2 tile and system energy model, the 64-document three-model validation, the SKY130 reuse layout and the commercial package. Wave 6A then added the R2 v2 pipelined drain, the multi-chip fabric model and the Tiny Tapeout package.

**Falsification as a habit.** Each research thread ends with a written decision, including when the answer is no:
- *Graphics* had an 8.21× speedup inside our own renderer. We stopped it when an independent direct FP32 shader beat it on every trajectory.
- *Log8 v2 cutoff* saved 7.17% mapped area. We stopped it when it cost energy on real DeepSeek data and raised NLL on all three models.
- *Bug-finding claims*: the frozen Phase 0 protocol returned INSUFFICIENT_EVIDENCE, and we kept that verdict.

We don't quit when a result is negative. We change direction and keep the negative result as a control.

**The 12–36 month plan: the path to real silicon.** This round funds four tracks. Each stage has an exit test, and the next tranche is released only if that test passes.

| Funded track | What it proves | Exit test |
|---|---|---|
| 1 · First fabricated CMOS: Tiny Tapeout SKY130 2×4 Log8 package, then the separate paired Log8/INT8 die | Real bench mW and pJ/dot | Official precheck pass. Measured energy per dot, Log8 vs INT8, on the same die |
| 2 · Retire the equal-quality risk: held-out, pre-registered 7B+ validation, Log8-aware QAT, full-block RTL closure | Quality at scale on documents we did not select on | A center8+k2 configuration whose 95% upper bound is under +0.02 and the partner's agreed budget, on held-out data |
| 3 · F2 board energy and batching: sustained-decode board J/token on the Combo 1 image, B=2 then B=4 | Joules per token on hardware, throughput per weight pass | Global signoff PASS, scoped R1 checks (clean on Combo 1), vendor reset review. Board joules per token |
| 4 · R2 MPW test chip: 64×4 tile, pipelined drain, real SRAM macros | Physical mJ/token against BF16 and INT8, for IP licensing or a fabless product | Measured block energy per dot at equal arithmetic, then equal-quality energy per token on a design partner's model |

| Window | Milestones |
|---|---|
| Next | Combo 1 F2 build done (22 December, 3/3 board runs). Route the R2 v2 drain with SRAM macros. Official Tiny Tapeout hardening and precheck |
| 0–6 months | Shuttle submission. Held-out 7B+ validation and Log8-aware QAT. F2 B=2 |
| 6–12 months | Paired Log8/INT8 SKY130 die with a power measurement plan. Sustained-decode board energy on F2. F2 B=4 |
| 12–24 months | MPW test chip with the R2 tile, pipelined drain and SRAM macros. First licensed evaluation kit (RTL + converters + Certify gates) |
| 24–36 months | IP licensing to an accelerator vendor or a fabless inference product, decided by the MPW data |

**In parallel, self-funding (not what this round funds).** EML Certify: 3 deposited scopes, then 10 audits, then CI gates. Exit test: a paid repeat or CI renewal from at least 2 buyers. It earns early revenue and brings warm introductions to silicon design partners.

## Question 3 · "How big can this get?"

**Top down, from structure rather than analyst figures.** Inference cost is set by bytes moved and joules spent per token. Log8 attacks both:
- **Bytes.** Weight bytes per token are half of BF16. The R2 model counts 417 MB against 832 MB off-chip per token at B=4.
- **Joules.** With the v2 pipelined drain, modeled energy per token at B=4 on HBM2 is 17.3382 mJ (center8), 18.0687 mJ (k2) and 18.0703 mJ (center8+k2), against 33.1306 mJ for BF16-input Q14 and 17.9175 mJ for INT8. Both two-byte key modes are 45.46% below BF16. The v1 serial-drain model gave 19.886 mJ (center8) and 21.442 mJ (k2) against 36.813 mJ, a 41.75–45.98% reduction.

If those savings survive silicon at equal quality, the addressable market is inference accelerator silicon and IP in general. That market is large, and we will cite sourced analyst figures in the deck rather than invent them here.

On memory-bound 70B–671B models, halving weight bytes against BF16 implies roughly half the HBM capacity per replica. The analytic fabric model makes this concrete. DeepSeek-V3 671B with center8+k2 fits in a minimum of 10 chips at 80 GB each, against 18 for BF16 and 9 for INT8. **That is capacity arithmetic, not a measurement.** We have now verified held-out accuracy at 7B/8B (`Qwen2.5-7B` & `Llama-3.1-8B`, Gate T1-2 `PASS` + `fresh_untouched_48`), while 70B–671B models remain untested and the "fewer chips" outcome depends on KV cache, activations, interconnect and quality on those models.

**Bottom up, from what we can sell.** The inputs below are explicit assumptions to be replaced by real conversion data.

| Line | Assumption | Year-1 revenue |
|---|---|---:|
| Certify fixed-scope audits | 10 audits × USD 4,000 (proposed, unvalidated price) | USD 40,000 |
| CI regression licenses | 3 conversions × price to be discovered | To be measured |
| Silicon design-partner NRE | 3 partners. Paid evaluation kits after the MPW data | To be measured |

**How to read the sizing.** The services wedge is not the venture-scale outcome. Its job is to fund customer discovery, create partner relationships and produce the workloads and quality budgets the silicon business needs. Venture scale comes from Log8 IP or silicon, gated on measured equal-quality energy per token.

**Adjacent wedges.**
- Zero-DSP FPGA inference for devices short on DSP blocks.
- Precision certification for GPU and Triton kernel teams. GPU execution in our harness exists but has not been benchmarked in a saved run.
- Formally checked C99 kernels for safety-critical embedded teams (Safety Foundry).
- Symplectic integrators for simulation (one 1.47× wall-clock win at one tolerance).

## Question 4 · "What is their exit?"

The strategic logic is that every buyer below pays for energy and bandwidth per token, or for verified numerical correctness. These are hypotheses about fit, not conversations we have had.

| Acquirer class | Why they would buy | Value-inflection trigger |
|---|---|---|
| NVIDIA, AMD | Low-precision formats and kernel verification across their software stacks | Certify adopted in CI by named kernel teams. Log8 equal-quality data at 7B+ |
| AWS (Annapurna), Google (TPU), Microsoft, Meta | Custom inference silicon. Energy per token at fleet scale | Measured MPW energy per token at equal quality on their model class |
| Groq, Cerebras, Tenstorrent, SambaNova, Etched-class startups | Multiplier-free datapath to raise compute density or cut SRAM and HBM bytes | Licensed evaluation kit integrated in a partner's simulator |
| Arm, Synopsys, Cadence | Licensable arithmetic IP plus a formal verification flow | Silicon-proven Log8 block with a characterization report |
| AMD-Xilinx, Altera and FPGA cloud operators | DSP-free transformer inference on existing devices | A customer design that fits only with zero DSPs |

**Standalone path.** A fabless inference-silicon company with a verified compiler and certification platform. An IPO is a 7–10 year outcome that requires silicon revenue. It is the upside case, not the plan.

**Milestones that move value.** First paid repeat audit → official shuttle precheck pass → measured silicon energy per dot → equal-quality energy per token at 7B or more on a partner workload → licensed IP or design win.

## Question 5 · "Do you know the numbers by heart?"

**Our numbers by heart.** One page, grouped by trust level. If it isn't on this sheet, the answer is "I'll send you the file".

**Physical silicon · AWS F2 Combo 1, 22 December 2026** · [R1_DIRECT32_LOG8_V2.md](../research/R1_DIRECT32_LOG8_V2.md#physical-aws-f2-combo-1-clean-cdc-build-and-board-run--22-december-2026)
- Image `agfi-0d3124de1dfde29ed` (commit `6c10387`). **3/3** fresh-reload runs, status `0x2f`, tokens `692 151649`, `96,672,352` beats, 0 protocol or timeout errors.
- Launch to done **244.314 / 244.502 / 244.411 ms** (median 244.411). About 122.2 ms per decision, 8.18 decisions/s. Hardware cycles about 24.42M at 100 MHz against 15.32M ideal-memory ATG cycles (1.594×).
- **46.52×** faster than our earlier 50 MHz F2 diagnostic (11,371 ms). **4.68× slower** than the RTX 4090 baseline (52.277 ms). +2.70% against Baseline 1.
- **10 W** average and 12 W maximum on the Vccint rail. 236,992 LUTs (18.18%), 638 RAMB36, 170 URAM, **0 DSPs**.
- Routed WNS +0.042 ns, WHS +0.010 ns, WPWS 0.000 ns. 100 MHz core setup +0.848 ns (worst R1 path +1.264 ns). 10,785/10,785 FIFO payload endpoints positive (+0.504 ns worst).
- `r1_scope`: **0 critical CDC, clock 0/0/0**. Signoff script verdict **FAIL** solely on `aws_shell_scope` (26 CDC, 35 `no_clock`, 883 unconstrained endpoints). 4/4 R1 design blockers cleared.
- Archived predecessor, Baseline 1 (21 December, `agfi-0cc6467295a5605cf`): 237.985 ms median, 11 W Vccint, WNS +0.017 ns, 8 R1 `CDC-11` fanout warnings, all now cleared.
- Context *(vendor spec)*: 100 MHz, 16 nm FPGA against a GPU at about 2.5 GHz on a 4 nm-class process with 450 W rated board power, about a 25× clock gap.

**Formal proofs (Lean 4.19.0)** · [README audit](../../README.md) · [BilinearKernels.lean](../../lean/EML/BilinearKernels.lean)
- **167** modules, **5,262** user-facing declarations (4,793 theorems), **0** axiom violations, `sorry = 0`. About 72% machine-generated.
- **13/13** bilinear identities proved (335 → 197 products, −41.19%).
- **18** Safety Foundry theorems, each audited to `{propext, Classical.choice, Quot.sound}`.
- Some README text still says 11 bilinear kernels. That text predates commit `3954548`.

**LLM evaluation (CPU, teacher-forced, 64 documents × 128 targets per model)** · [R1_Q14_MULTI_MODEL.md](../research/R1_Q14_MULTI_MODEL.md) · [R1_FULL_BLOCK_LOG8_64DOC.md](../research/R1_FULL_BLOCK_LOG8_64DOC.md)
- **24,576** targets across three models.
- Projections, Log8-Q14 minus INT8-Q14: DeepSeek **−0.05370**, SmolLM2 **−0.04875**, Pythia **−0.02374** nats/token.
- DeepSeek Log8-Q14 minus BF16: **+0.00077** [−0.00684, +0.00844].
- Full block, center8+k2 minus BF16: DeepSeek **+0.019492**, SmolLM2 +0.076487, Pythia +0.030920. Full INT8: +0.137449, +0.136272, +0.159764.
- DeepSeek center8+k2 with 8-bit residuals: **+0.011251** [+0.001069, +0.021009].
- INT8 scored over twice as many targets per second on CPU in all three runs.
- Earlier: 1,113/1,113 greedy decisions matched dense on DeepSeek (maximum chat logit difference 1.52 × 10⁻¹¹).

**Pre-layout and pre-silicon ASIC** · [R2_SILICON_ARCHITECTURE.md](../research/R2_SILICON_ARCHITECTURE.md) · [R1_CHIP_LOG8_REUSE.md](../research/R1_CHIP_LOG8_REUSE.md)
- R2 modeled mJ/token at B=4 on HBM2: center8 **19.886**, k2 **21.442**, INT8 **20.766**, BF16-input Q14 **36.813**. That is **−45.98% / −41.75%** against BF16, and **−4.24% / +3.26%** against INT8.
- k2 idle-logic leakage: **2.41 mJ/token**. Clock gating cuts Log8 tile energy by **11.28%**.
- Tile area: Log8 0.245921 mm² against INT8 0.299921 mm² (with ICG, mapped, Nangate45).
- SKY130 1×1 tile: 0 local LVS and DRC violations. Setup slack +24.5670 (tt), +12.5320 (ss) and +29.2278 ns (ff) at 25 MHz. 347.99367 pJ/dot (reuse variant, post-fill gate replay).
- Paired SKY130 chip: Log8 **+2.18%** energy against INT8. The ranking reverses at small scale.

**R2 v2 pipelined drain · Wave 6A, 22 December 2026 (pre-layout gate VCD and scenario model)** · [R2_SILICON_ARCHITECTURE.md](../research/R2_SILICON_ARCHITECTURE.md#v2-pipelined-drain--22-december-2026)
- k2 idle leakage at B=4: **2.411222 → 0.325366 mJ/token (−86.51%)**. Throughput **1.763 → 7.794 tokens/s (4.42×)**.
- B=4 HBM2 mJ/token: center8+k2 **18.0703**, k2 18.0687, center8 17.3382, INT8 17.9175, BF16-input Q14 33.1306. Center8+k2 is **−45.46%** against BF16 and **+0.85%** against INT8 (about 0.15 mJ/token).
- B=1 HBM2: center8+k2 64.4459 against INT8 65.6284 and BF16 122.7610. It is below **both**, by 1.80% and 47.50%.
- 138 ICGs. One shared 9-bit-address exp2 ROM. Signed 25-bit Q10 residual register.
- Quality pilot (software mirror, 4 DeepSeek openings, 512 tokens): **+0.005357** nats/token (4.896742 against 4.891385). Two of the four openings exceeded +0.02. Icarus matched **28,672** real QK passes. The decoder itself ran in software.

**Multi-chip R2 fabric · Wave 6A (analytic model; software bit-exact check)** · [R2_MULTI_CHIP_FABRIC.md](../research/R2_MULTI_CHIP_FABRIC.md)
- Llama 3 70B, 8 chips, NVLink4 ring, B=4, T=2,048: **27.45 tokens/s**, **844.50 mJ/token**. That is −45.29% against BF16 (1543.62) and −1.60% against the INT8/FP8 proxy (858.19). INT8 delivers 30.70 tokens/s and BF16 29.20.
- DeepSeek-V3 671B needs at least **10 chips** (INT8 9, BF16 18). At 64 chips: 6720.43 mJ/token, **−11.41%** against INT8/FP8 and **−29.75%** against BF16. EP at 16 chips gives 13.90 tokens/s, against 5.90 for TP.
- Sharded Q10 check: **18,432** real DeepSeek layer-14 outputs at TP = 2, 4 and 8, **0 differing bits**. This covers the proposed Q10 arithmetic, not the existing Q14 RTL.

**Tiny Tapeout IHP 27a submitted & SKY130 official CI green (23–24 December 2026)** · [TT_IHP27A_SUBMISSION.md](../research/TT_IHP27A_SUBMISSION.md) · [TT_SKY130_SUBMISSION.md](../research/TT_SKY130_SUBMISSION.md)
- **Submitted on `Tiny Tapeout IHP 27a` (`ihp-sg13cmos5l`, 130 nm, `202 × 155 µm`):** `tt_um_kartar_r1_log8` (`ef1e859`) closed **`50 MHz` (`20 ns`)** with `+5.121 ns` setup (`67.2 MHz` ceiling), `+0.142 ns` hold, `3,169` cells (`77.83%`), `0 $mul`, `0.460 mW` (`~217 GOPS/W`), `gl_test` PASS, **`10/10` KLayout DRC**; RP2040 bring-up script ready; awaiting foundry fabrication.
- **Official `SKY130` CI verified:** `tt_um_r1_log8_reuse` (`5f6ad2f`) closed **`25 MHz` (`40 ns`)** with `+6.973 ns` setup, `2,490` cells, `0.264 mW`, `gl_test` PASS, **`19/19` Magic+KLayout precheck**. Pin-level Icarus: tiny LLM all 64 logits identical; DeepSeek `8×128` slice `2,084` clocks, `0` differing bits.

**7B/8B Held-Out Validation, Brand-New `fresh_untouched_48` & Baselines (`HELDOUT_REAL`, H100, 23–24 December 2026)** · [LOG8_7B_HELDOUT_RESULTS.md](../research/LOG8_7B_HELDOUT_RESULTS.md) · [LOG8_7B_BASELINES_AND_FRESH_EVAL.md](../research/LOG8_7B_BASELINES_AND_FRESH_EVAL.md)
- Frozen `heldout_96` (`12,288` targets/model): 1-byte `Log8-LoRA` (`k2=0%`, `0` muls) cleared joint `m=12` Gate T1-2 (`PASS`: `Qwen2.5-7B` **`+0.003061`**, Holm `+0.017386`, `37.0×` < `INT8-full`; `Llama-3.1-8B` `+0.014970`, `4.33×` < `INT8-full`).
- Brand-new strictly disjoint **`fresh_untouched_48`** (`6,144` targets): **`Qwen2.5-7B` `Log8-LoRA` `+0.003265`** (`+0.33%` PPL vs un-tuned BF16, **`25.1×` < `SmoothQuant-INT8`**); **`Llama-3.1-8B` `Log8-LoRA` `+0.004738`** (`+0.48%` PPL vs un-tuned BF16, **`2.84×` < `FP8-E4M3`**, `10.47×` < `INT8-full`). On 50-problem 4-shot GSM8K (`Llama-3.1-8B`), zero-grad `SmoothLog8` scored **`34/50` (`68.0%`)**, tying `SmoothQuant-INT8` (`34/50`) and beating `BF16` (`33/50`) and `FP8-E4M3` (`27/50`, `54.0%`). *(Disclosures: `Log8-LoRA` is compared against un-tuned `BF16`, so until a matched `BF16+LoRA` control runs on fresh data, part of its gain may come from extra calibration-split training; Qwen uncentered `bfloat16` eager generation broke `BF16` `7/50` and `FP8-E4M3`, so Qwen GSM8K preservation is untested and `Log8 vs FP8` claims rest strictly on `Llama-3.1-8B`.)*

**R2 SRAM Physical P&R, F2 B=2 URAM288 Timing Closure, `EML.Covering` & R3 Complex PE (24 December 2026)**
- **R2 `64×4` + 64 KiB SRAM P&R** ([R2_SRAM_PHYSICAL_PNR.md](../research/R2_SRAM_PHYSICAL_PNR.md)): `159.19 MHz` extracted `Fmax` (`+3.7181 ns` setup, `+0.0541 ns` hold), `0` DRC, `0` antenna, `1` residual max-cap (down from `28`), `76.908 mW` issue (`630,690/630,690` VCD pins), `19.078 mJ/token` w/ LP SRAM (`59.377 mJ/token` raw un-sleeped `fakeram45`).
- **AWS F2 `B=2` URAM288 Physical Board Run (`a131c9c`, `agfi-047528b7765ee181a`, `PHYS` + `ROUTED`)** ([R1_DIRECT32_LOG8_V2_B2.md](../research/R1_DIRECT32_LOG8_V2_B2.md)): `RAMB36` slashed `1,477 → 241` (`11.95%`), `535,278` LUTs (`41.06%`), `0` R1 DSPs, `0` R1 CDCs, global **`WNS +0.038 ns`, `WHS +0.006 ns`, `WPWS 0.000 ns`** (`0` failing endpoints). Passed **3/3 fresh-reload physical `f2.6xlarge` runs**: status `0x2f`, Context 0 `692 151649` + Context 1 `92 609` (**4 decisions** on identical `96,672,352` weight beats), median **`335.676 ms`** (`33,507,980` cycles @ 100 MHz) = **`83.9 ms/decision`** (**`11.92 decisions/s`**, **`1.46×`** physical speedup over `B=1`, narrowing per-decision RTX 4090 ratio **`4.68× → 3.21×`**), **`9 W` avg / `13 W` max Vccint**, `0` PCIe/DMA/AXI errors.
- **Universal Covering & R3 Complex `Sheet | Flat` PE** ([COVERING_LAWBOOK_LIFT.md](../research/COVERING_LAWBOOK_LIFT.md), [R3_1_PE_PHYSICAL_PNR.md](../research/R3_1_PE_PHYSICAL_PNR.md)): `EML.Covering` compiled (`0` `sorry`); `668/675` (`98.96%`) non-global laws probe-true (`7` counterexamples, `E-007`). Routed 45 nm `pe_r3_unified` (`0 $mul`, `0` DRC, **`370.76 MHz`**) beats 4-mul `pe_int8_complex` by **`1.487×` area** and **`1.404×` Complex-MAC energy** (`CONDITIONAL` vs `2.0×` gate).

**Commercial unit economics (proposed, unvalidated)** · [OUTREACH_AND_SOW.md](../../EML-based%20Products/eml-certify/OUTREACH_AND_SOW.md)
- Certify fixed-scope audit **USD 4,000**: 50% at kickoff, 50% at acceptance, 5 business days, one kernel pair.
- Status: pre-revenue, first audits launching. The price is to be validated by the first deposits. Bug-detection recall claims: **none** (Phase 0 INSUFFICIENT_EVIDENCE: 3/35 bug pairs and 1/34 controls admitted).

## Distribution is built by hand

Nobody will discover a numerical-verification startup by accident. The first 10 Certify buyers and the first 3 silicon partners come from hand-built, one-at-a-time work that I lead. The full execution plan is the [30-day playbook](../commercial/COMMERCIAL_OUTREACH_PLAYBOOK.md).

1. **Pick people with a live release decision.** Look for engineers who have merged or proposed activation, softmax, normalization or quantized-GEMM kernel changes in public repositories (vLLM, SGLang, TensorRT-LLM, FlashInfer, PyTorch Inductor, Triton kernels, llama.cpp). The commit is the evidence that a precision decision exists.
2. **Lead with work, not a pitch.** Offer a free 15-minute teardown of one public kernel: its error enclosure on a stated domain, the worst input found and the replay command. Send findings privately to the maintainers first. Never publish a claimed defect in someone else's code before they have seen it.
3. **Convert to a fixed scope.** A USD 4,000, five-business-day SOW with a frozen domain, precision, reference and budget. NO-GO and UNRESOLVED are valid deliverables.
4. **Expand from the gate.** A CI gate that blocks a release becomes a recurring license. Teams with an energy or bandwidth problem become Log8 design partners: an FPGA evaluation, then RTL and converters under NDA.
5. **Silicon partners are three conversations, not a funnel.** For each, we bring the F2 run, the R2 model and the open quality question, and asks for a model, a quality budget and a power envelope.

**What we will report each week.** Conversations, teardowns delivered, SOWs signed and money collected. The board sees the counts, including zeros.
