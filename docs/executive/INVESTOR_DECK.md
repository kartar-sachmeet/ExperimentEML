# ExperimentEML · Investor Pitch Deck (12 slides + appendix)

**Kartar AI Labs · 24 December 2026 · Partner-meeting edition, round 4**

Companion files: [interactive HTML deck](INVESTOR_DECK.html) · [diligence Q&A and storyline](VC_DILIGENCE_QA_AND_STORYLINE.md) · [pre-read](EXECUTIVE_SUMMARY_AND_VC_PREREAD.md) · [paper](../paper/ZERO_MULTIPLIER_LOG8_TRANSFORMERS.md) · [trust boundary](../../TRUST_BOUNDARY.md)

**Rules for this deck.** Every measured or modeled number is copied from a repository report, or computed from one by `docs/paper/verify_log8_paper_numbers.py`. Each slide carries exactly the evidence grade its numbers have, and nothing is rounded up. The script checks that each number exists in a source. It cannot check comparisons, grades or versions, so those were checked by hand against the reports linked on each slide. The handful of hardware context figures marked *(vendor spec)* (process node, clock and rated board power of the FPGA and the GPU) come from public AMD and NVIDIA specifications, not from our measurements.

**How each slide reads.** Truthful metric → plain-English context (why it happens) → concrete next step (what it unlocks). Projections, hypotheses and plans are labelled as such.

**Structure.** Slides 1–12 are the presentation and end on the roadmap and the ask. Slide 13 is the appendix: verified metrics and the source ledger. The five VC seminar questions are answered in the [Q&A](VC_DILIGENCE_QA_AND_STORYLINE.md#part-2--the-5-vc-seminar-questions) and the [pre-read](EXECUTIVE_SUMMARY_AND_VC_PREREAD.md).

**Ten-minute cut.** S1+2 (1:00) · S3 (0:40) · S4 (1:30) · S5 (1:15) · S6 (1:30) · S7+8 (0:45) · S9 (0:30) · S10 (1:15) · S11 (0:45) · S12 (0:50). Detailed numbers stay in the appendix.

### Evidence grades used

| Tag | Grade | What it is | What it is not |
|---|---|---|---|
| `PHYS` | **Physical Measurement** | AWS F2 `f2.6xlarge` board runs: status registers, tokens, beat counters, host wall clock, Vccint rail power | Board energy per token, sustained decode |
| `LEAN` | **PROVED_LEAN4** | Lean 4.19.0 kernel, pinned Mathlib, axioms `{propext, Classical.choice, Quot.sound}` only | Anything outside the stated theorem. The Log8 PE is **not** Lean-proved |
| `CPU` | **CPU 24,576-Token Eval** | Teacher-forced NLL, 3 × 8,192 targets, paired document bootstrap | Independent holdout, generation quality, models above 1.5B |
| `VCD` | **Synthesized Pre-Layout Gate VCD** | Yosys 0.62 / Nangate45 netlists, zero-delay power on replayed activity | Placement, CTS, parasitics, SRAM macros, silicon |
| `MODEL` | **Analytic Multi-Chip Model** | `system_energy.py` and `r2_fabric/simulator.py` equations with stated constants | Measured throughput, contention, switches, thermal |
| `PNR` | **Local SKY130 P&R** | LibreLane / OpenROAD with local KLayout LVS and DRC | Official precheck, omitted foundry rules, fabrication |

The paper's Table 1 adds three auxiliary grades, so that no result is filed under a stronger grade than it has. **Vendor Routed Report** (`ROUTED`) covers Vivado post-route reports and the signoff audit. **RTL Simulation** (`RTL`) covers Verilator, Icarus and cocotb runs against independent references. **Software Bit-Exact Check** (`BITEXACT`) covers integer arithmetic on real weights. Commercial lines are marked **Proposed / Target / Unknown**, and roadmap items **Plan**. None of those is evidence.

---

## Slide 1 · Cover

**Title.** ExperimentEML / Kartar AI Labs: Zero-Multiplier Logarithmic AI Silicon & Formal Kernel Verification

**Takeaway headline.** We are building a one-byte, multiplier-free arithmetic for LLM inference, and we fund the road to it by certifying that inference teams can cut precision without breaking release targets.

- **What runs & is submitted today:** Log8 decoders passed **3/3 physical AWS F2 board reloads at both `B=1` (`244.411 ms`, `10 W`) and `B=2` dual-context weight sharing (`335.676 ms` for 4 decisions = `83.9 ms/decision`, `11.92 decisions/s`, `1.46×` speedup on `1×` weights, `9 W` avg Vccint, `0` DSPs, `0` R1 CDCs, `PHYS`)**; 1-byte `Log8-LoRA` cleared 7B/8B Gate T1-2 (`PASS`) and beat `FP8-E4M3` (`2.84×`) & `SmoothQuant-INT8` (`25.1×`) on brand-new fresh data (`HELDOUT_REAL`); and a `50 MHz` zero-multiplier chip (`tt_um_kartar_r1_log8`) is **submitted on Tiny Tapeout IHP 27a** (`10/10` KLayout DRC, `0.460 mW`).
- **What we sell first:** EML Certify, a five-business-day precision audit of one kernel change, at a proposed USD 4,000. We are pre-revenue and launching the first audits now.
- **What we are raising for:** the path to commercial silicon — paired Log8/INT8 silicon measurement, sustained F2 board energy, R2/R3 MPW with low-leakage foundry SRAM, and 70B scale.
- **The arithmetic.** For nonzero magnitudes, log₂ of the product equals the sum of the logs: `log₂|w·x| = log₂|w| + log₂|x|`. A zero code on either input bypasses the term and contributes 0.

**Visual / chart spec.** Left: title, opening line and three small cards (F2 run · first product, pre-revenue · what the raise funds). Right: the Log8 PE glyph. An activation code and a weight code feed an 8-bit adder, then an 8-entry table, a barrel shifter, sign XOR and a signed 32-bit accumulator. A zero-bypass path runs around the adder. The formula is printed under the glyph. Proof counts (Lean, 24,576 targets) move to the appendix, slide 13.

**Evidence grade.** `PHYS` (board run), `ROUTED` (0 DSPs). Commercial line **Proposed**. Raise **Plan**.

**Speaker notes (30 s).** "We're building a one-byte log format where multiplying an activation and a weight becomes adding two small codes. It has already run a real DeepSeek fixture on a physical FPGA with zero DSP blocks. Our first product, launching now, is a fixed-scope precision audit at a proposed USD 4,000, and it puts us in the room with the kernel teams who make these decisions. This round funds the path to real silicon, and I'll show you exactly where each piece stands."

---

## Slide 2 · The Wall

**Title.** The Wall: AI Inference Is Memory-Bandwidth & Energy Bound

**Takeaway headline.** At B=1, dense decode streams every active weight once per token, and batching amortizes those reads. Bytes and multipliers set the bill, and full INT8 costs quality. Log8 attacks all three.

| R2 v2, B=4, T=2,048, HBM2, 45 nm SRAM proxy | BF16-input Q14 | INT8 | Log8 center8+k2 |
|---|---:|---:|---:|
| Off-chip bytes per token (`MODEL`) | 832,370,688 | 417,118,208 | 432,285,696 |
| Integrated cluster area, tile + two lanes, mm² (`VCD`) | 0.369537 | 0.320741 | 0.267190 |
| Issue power, mW (`VCD`) | 54.8783 | 42.9437 | 35.5850 |

- **Bytes.** One-byte weights halve the *weight* bytes against BF16. Total traffic also includes KV, scales and metadata: center8+k2 moves 1.93× fewer off-chip bytes than BF16 (432,285,696 against 832,370,688), and slightly more than INT8 because of its second key byte.
- **Multipliers.** The Log8 PE has one 8-bit adder, an eight-entry coefficient table, a barrel shifter, a conditional negation and a 32-bit accumulator. No multiplier. Yosys rejected inferred multiplier and MACC cells in the Log8 cluster. That is why the Log8 cluster is **1.20× smaller** and draws **1.21× less issue power** than the INT8 cluster in this pre-layout comparison.
- **INT8 quality.** Full INT8 Q20 blocks added **+0.137449**, **+0.136272** and **+0.159764** nats/token over BF16 on DeepSeek, SmolLM2 and Pythia (`CPU`).
- **Why a log grid can help (interpretation, not separately measured).** For codes inside the representable range, rounding error per component is bounded *relative* to its magnitude, about ±4.4% at half a 1/8-octave step. A uniform INT8 grid has a fixed absolute step from zero to the row peak.

**Visual / chart spec.** Left: horizontal bars of off-chip bytes per token, drawn to scale (BF16 full width; INT8 and center8+k2 just over half). Below: a three-row table of v2 cluster area and issue mW. Right: bullets, with an amber interpretation box.

**Evidence grade.** `MODEL` (bytes), `VCD` (area, mW), `CPU` (INT8 loss). DRAM energy per bit is a literature anchor, not our measurement.

**Speaker notes (30 s).** "At batch one, dense decode streams every active weight once per token. Batching spreads those reads, but the bill is still bytes and joules. BF16 moves almost twice the bytes of our combined mode. Multipliers cost area and power, and with none, our cluster comes out 1.20 times smaller than INT8's in pre-layout synthesis. INT8 fixes bytes, but full INT8 blocks lose more than a tenth of a nat per token on all three models."

---

## Slide 3 · The Story Arc (EML Math → Current Chip)

**Title.** The Story Arc: from `eml(a,b) = exp(a) − Log(b)` to the R2 chip we are pursuing

**Takeaway headline.** One operator gave us a multiplier-free arithmetic. Lean proves the selected identities, RTL tests check the fixed-point hardware, board counters check one fixture, and R2 and the fabric are the projections we now want to build.

| # | Stage | Key result | Grade |
|---:|---|---|---|
| 1 | EML operator | `eml(a,b) = exp(a) − Log(b)` with the constant 1 generates the elementary functions [Odrzywołek 2026]. In log space a product becomes a sum | Mathematics |
| 2 | Lean 4 library | **167** modules, **5,262** declarations, **0** axiom violations, `sorry = 0`. **13/13** bilinear kernels (335 → 197 products). About 72% machine-generated | `LEAN` |
| 3 | Log8 Q14 PE | Sign + 7-bit code. Term = `C[k mod 8] >> floor(k/8)`, each at most 16,384. No multiplier | `RTL` |
| 4 | 1.5B + 7B/8B eval | **24,576** CPU targets (3 families) + **7B/8B H100 held-out & brand-new `fresh_untouched_48`**: `Log8-LoRA` (`0` muls) clears Gate T1-2 (`PASS`, `+0.003061` vs un-tuned BF16; matched `BF16+LoRA` control pending) and scores `+0.004738` vs `FP8-E4M3` `+0.013449` on Llama & `+0.003265` vs `SmoothQuant-INT8` `+0.081871` on Qwen; Llama zero-grad `SmoothLog8` `34/50` (`68.0%`) GSM8K vs `FP8-E4M3` `27/50` | `CPU`, `HELDOUT_REAL` |
| 5 | AWS F2 FPGA (`B=1` & `B=2`) | **3/3 physical board reloads at both `B=1` (`244.411 ms`, `10 W`) & `B=2` (`agfi-047528b7765ee181a`, `335.676 ms` for 4 decisions = `83.9 ms/dec`, `11.92 dec/s`, `1.46×` on `1×` weights, `9 W` avg Vccint, `0` R1 DSPs, `0` R1 CDCs)** — cuts per-decision RTX 4090 ratio `4.68× → 3.21×` | `PHYS`, `ROUTED` |
| 6 | R2 + R3 45 nm ASIC | R2 `64×4` + 64 KiB SRAM routed at **`159.19 MHz`**, `0` DRC (`19.078 mJ/token` w/ LP SRAM; `17.3382 mJ/token` analytic 1-byte `center8`: **−3.23% vs INT8**, **−47.67% vs BF16**). R3 Complex `Sheet \| Flat` PE routed at **`370.76 MHz`**, `0` muls, `0` DRC (`1.487×` smaller / `1.404×` lower energy vs 4-mul `INT8×2`) | `PNR`, `VCD` → `MODEL` |
| 7 | Multi-chip fabric | Llama 3 70B on 8 chips at **844.50** mJ/token. DeepSeek-V3 671B in at least **10** chips | `MODEL` |
| ↳ | Submitted Tiny Tapeout silicon | **Submitted on IHP 27a** (`tt_um_kartar_r1_log8`, `50 MHz`, `10/10` DRC, `0.460 mW`, `0 $mul`) + green SKY130 CI (`19/19` precheck, `25 MHz`) | Official CI · Submitted |

- Lean covers the EML library and selected identities. It does **not** cover the PE, the FPGA image or the ASIC tile. A Lean model of the PE is open work.

**Visual / chart spec.** Seven-node horizontal timeline (inline SVG). A dashed "formal boundary" sits between nodes 2 and 3, labelled "Lean proves selected identities; the hardware is tested, not proved." A separate branch drops from node 3 to a "SKY130 shuttle package" box, so the shuttle reads as a side branch, not the end of the chain. Grade chips per node. The 70B/671B node carries `MODEL` only.

**Evidence grade.** Per node as tabled.

**Speaker notes (30 s).** "We started with mathematics: one operator, exp minus log, that builds the elementary functions. Lean proves selected identities in that library. The hardware consequence is simple and powerful: in log space, products become sums. That gave us a PE with no multiplier. RTL simulation checks the fixed-point hardware, board counters check one real fixture, and R2 and the fabric are what we want to build next. The shuttle package is our first step onto real CMOS."

---

## Slide 4 · Why Log8 Works (And The Cliff We Solved)

**Title.** Why Log8 Works: Near-BF16 Next-Token Accuracy Where Full INT8 Breaks

**Takeaway headline.** In plain English: on DeepSeek, Log8 attention predicts as many correct next tokens as BF16 while full INT8 loses over a hundred. We solved the one-byte post-RoPE key cliff and validated 1-byte `Log8-LoRA` at 7B/8B on frozen held-out and brand-new untouched corpora (Gate T1-2 `PASS`, beating `FP8-E4M3` and `SmoothQuant-INT8`).

**Accuracy in plain English (correct next tokens out of 8,192 per model, `CPU`).** A 45% modeled energy saving is **not** a 45% accuracy loss. These are the next-token counts for the center8+k2 mode that slide 6 models.

| Model (family) | BF16 | Log8 center8+k2 | Full INT8 | Perplexity vs BF16: Log8 / INT8 |
|---|---:|---:|---:|---:|
| DeepSeek-R1-Distill-Qwen-1.5B (Qwen2) | 2,556 | **2,556** (Q20) · **2,561** (8 residual bits) | 2,443 | **+2.0% / +1.1%** · INT8 +14.7% |
| Pythia-410m (GPT-NeoX) | 3,216 | **3,227** (10 residual bits) | 3,068 | **+3.0%** · INT8 +17.3% |
| SmolLM2-360M (Llama) | 3,607 | **3,562** (10 residual bits), 0.55 points of 8,192 behind | 3,486 | **+7.2%** · INT8 +14.6% |

Residual-bit settings were picked from a sweep on the same 64 documents, and the counts are point values. The paired loss intervals are below.

**Chart title: "Q20 full blocks: no 95% upper endpoint is under +0.02 yet."**

| Model (family) | Log8-Q14 − INT8-Q14, projections | center8+k2 − BF16, Q20 full block [95% CI] | Full INT8 − BF16 | Closer to BF16 than INT8 |
|---|---:|---:|---:|---:|
| DeepSeek-R1-Distill-Qwen-1.5B (Qwen2) | **−0.05370** | **+0.019492** [0.009066, 0.029474] | +0.137449 | **7.05×** |
| SmolLM2-360M (Llama) | **−0.04875** | +0.076487 [0.067482, 0.085581] | +0.136272 | 1.78× |
| Pythia-410m (GPT-NeoX) | **−0.02374** | +0.030920 [0.022467, 0.039305] | +0.159764 | 5.17× |

- **The cliff (four-opening pilot, 512 targets, all vs BF16).** Full one-byte Log8 blocks: **+0.46265** [+0.31734, +0.60796]. Extra Log8 byte on Q only: +0.43467. Extra byte on K only: −0.00728 [−0.02171, +0.00716]. Centered keys, one byte: +0.02135. The loss sits in post-RoPE keys in QKᵀ.
- **The fix.** center8 subtracts a fixed per-sequence reference key after RoPE, which is exact under softmax shift invariance. k2 adds a second Log8 correction byte for K. Hypothesis: a large shared (DC-offset-like) key component carries a large absolute error into every score. That mechanism is an interpretation, not separately measured.
- **Eight fractional residual bits.** DeepSeek center8+k2 reaches **+0.011251** [+0.001069, +0.021009], **12.2×** closer to BF16 than INT8, with 21 signed bits observed. Its upper endpoint is just above +0.02. A common **25-bit signed Q10** register replays all three Q10 traces.
- **Why SmolLM2 lags (hypothesis tested at 7B/8B below).** On 360M SmolLM2 the combined fix is worse than projections alone (+0.076487 against +0.052541), though still 1.78× closer to BF16 than INT8. Our working hypothesis was that a 360M model packs its information into tighter, less redundant activations, while 7B+ models carry sharper heavy-tailed outliers where log spacing helps more — and that Log8-aware fine-tuning (LoRA QAT) would close the remaining gap. The 7B/8B H100 evaluation below directly confirmed both predictions.
- **7B/8B held-out & brand-new `fresh_untouched_48` (`HELDOUT_REAL`, H100, 23–24 December):** The SmolLM2 hypothesis held at 7B/8B scale. On frozen `heldout_96` (12,288 targets/model), zero-shot 1-byte `center8` (`k2 = 0%`, `0` muls) beat `INT8-full` `3.66×` on `Llama-3.1-8B` (`+0.017718` vs `+0.064821`) and `2.15×` on `Qwen2.5-7B` (`+0.052741` vs `+0.113295`). Adding exact offline diagonal smoothing (`α=0.5`, `0` HW ops) + Cosine Rank-16 LoRA cleared Gate T1-2 (`PASS`: `Qwen2.5-7B` `+0.003061` vs un-tuned BF16, Holm upper `+0.017386`, `37.0×` < `INT8-full`). On brand-new strictly disjoint **`fresh_untouched_48`** (`6,144` targets, `0%` overlap), **`Log8-LoRA`** scored **`+0.003265`** on `Qwen2.5-7B` (`+0.33%` PPL vs un-tuned BF16, **`25.1×` < `SmoothQuant-INT8`**) and **`+0.004738`** on `Llama-3.1-8B` (`+0.48%` PPL vs un-tuned BF16, **`2.84×` < `FP8-E4M3`**, **`10.47×` < `INT8-full`**). On 50 untouched GSM8K problems, `Llama-3.1-8B` zero-grad `SmoothLog8` scored **`34/50` (`68.0%`)** vs `BF16` `33/50` (`66.0%`), `SmoothQuant-INT8` `34/50` and `FP8-E4M3` `27/50` (`54.0%`). *(Disclosures: `Log8-LoRA` is compared against un-tuned `BF16`, so until a matched `BF16+LoRA` control runs on fresh data, part of its gain may come from extra calibration-split training; Qwen uncentered `bfloat16` eager generation broke `BF16` `7/50` and `FP8-E4M3`, so Qwen GSM8K preservation is untested and `Log8 vs FP8` claims rest strictly on `Llama-3.1-8B`.)*
- **Why INT8 runs faster on our CPU.** INT8 scored over twice as many targets per second on CPU. x86 has native INT8 SIMD instructions and none for Log8, so our CPU runs emulate Log8 in software (interpretation). That is the case for Log8 in native silicon, where its cluster is 1.20× smaller and draws 1.21× less issue power than INT8 (`VCD`, slide 2).

**Visual / chart spec.** Top left: the plain-English accuracy table (correct counts out of 8,192, with perplexity change). Below: a dot-and-whisker chart titled as above. x-axis is Δ NLL vs BF16 (nats/token), with three model rows. Each row has a green dot and CI whisker for center8+k2 (value and interval printed) and a grey dot for INT8-full. A vertical dashed line at +0.02 is labelled "budget". Right: the pilot cliff panel (full +0.46265, Q-only +0.43467, K-only −0.00728) and three "why" boxes: SmolLM2, shared corpus, CPU speed.

**Evidence grade.** `CPU` (CPU 24,576-Token Eval; pilot on 512 targets). Cluster ratios `VCD`. SmolLM2 and CPU-speed explanations are **Hypothesis / interpretation**.

**Speaker notes (30 s).** "Here's accuracy in plain English. On DeepSeek, Log8 gets the same 2,556 next tokens right as BF16, while full INT8 drops to 2,443. On Pythia it gets 3,227 against BF16's 3,216. Even tiny SmolLM2 is within half a point. In the pilot, one-byte attention fell off a cliff. We traced it to post-RoPE keys and fixed it with centering and a second key byte. DeepSeek ends 7 to 12 times closer to BF16 than INT8. The gate we haven't cleared yet is a 95% bound under our budget on held-out data, and that's what the 7B+ run measures."

---

## Slide 5 · Physical Silicon Proof (AWS F2 VU47P)

**Title.** Physical Proof on an AWS F2 VU47P

**Takeaway headline.** A 100 MHz FPGA running our zero-multiplier datapath matched two DeepSeek decisions in 3/3 reloads, using 18.18% of the chip and no DSPs. Our own R1 logic is fully clean: every design blocker cleared, zero CDC findings and zero clock findings. The global verdict reads FAIL only because our script also audits Amazon's locked shell.

| Run | Status | Tokens | Weight beats | HW cycles (100 MHz) | `launch_to_done_ms` |
|---:|---|---|---:|---:|---:|
| 1 | `0x2f` | `692 151649` | 96,672,352 | 24,417,501 | 244.314 |
| 2 | `0x2f` | `692 151649` | 96,672,352 | 24,419,262 | 244.502 |
| 3 | `0x2f` | `692 151649` | 96,672,352 | 24,419,891 | **244.411** |

- **Observed on the board** (`PHYS`): status, tokens and exact beat counts on all **32** HBM2 ports, 0 protocol or timeout errors. Image `agfi-0d3124de1dfde29ed` (22 December, Combo 1 clean-CDC build), DeepSeek-R1-Distill-Qwen-1.5B two-decision fixture. The 56 layer hashes and both 151,936-logit hashes were checked in RTL simulation, not on the board.
- **Latency at B=1, excluding staging:** 244.411 ms launch to done (median), against 52.277 ms for a BF16 RTX 4090 at batch one. That is **4.68× the time**. It is +2.70% against our 21 December Baseline 1 image (237.985 ms), matching the pre-registered 244–246 ms expectation for the two added pipeline registers.
- **Why the gap exists.** This compares a 100 MHz, 16 nm FPGA *(vendor spec)* using 18.18% of its LUTs, 0 DSPs and 10 W on the Vccint rail against a GPU clocked at about 2.5 GHz on a 4 nm-class process with a 450 W rated board power *(vendor spec)*. That is about a 25× clock gap. It is context, not a normalized result, and 10 W is one rail, not board energy per token.
- **Physical `B=2` weight sharing verified on AWS `f2.6xlarge` (24 December, `agfi-047528b7765ee181a`, `PHYS`).** Migrating scratchpad storage to `R1_ULTRA_SCRATCH` (`78 + 78` URAM288s, `241` RAMB36 = `11.95%`, `535,278` LUTs = `41.06%`, **`0` R1 DSPs**, `0` R1 CDCs) closed global timing (`WNS +0.038 ns`, `WHS +0.006 ns`, `WPWS 0.000 ns`, `0` failing endpoints) and passed **3/3 fresh-reload physical `f2.6xlarge` runs**: status `0x2f`, Context 0 `692 151649` + Context 1 `92 609` (**4 decisions** on the exact same `96,672,352` weight beats), median **`335.676 ms`** (`33,507,980` cycles @ 100 MHz) = **`83.9 ms/decision`** (**`11.92 decisions/s`**, **`1.46×`** physical speedup over `B=1` Combo 1, cutting per-decision latency **−31.33%** and narrowing the per-decision RTX 4090 ratio from **`4.68×` → `3.21×`**), at **`9 W` avg / `13 W` max Vccint** and `0` errors. *Native silicon:* R2 moves the same zero-multiplier datapath to an ASIC (`159.19 MHz` routed with 64 KiB SRAM; `−47.67%` vs BF16 and `−3.23%` vs INT8 for 1-byte `center8` at B=4).
- **R1 core results** (`ROUTED`): 0 DSPs, 236,992 LUTs (18.18%), 3,164 fewer than Baseline 1. All 643,598 nets routed. Global WNS +0.042 ns, WHS +0.010 ns, WPWS 0.000 ns, with 0 failing endpoints. **100 MHz core setup slack +0.848 ns** (worst R1 path +1.264 ns), up from +0.017 ns in Baseline 1. All four R1 design blockers cleared: 0 overridden DPOs, 10,785/10,785 FIFO payload endpoints positive (worst +0.504 ns), 0 REQP-1773, 0 R1 DSPs. **`r1_scope` is 100% clean:** `critical_cdc = 0`, and 0 `no_clock` pins, 0 constant clocks, 0 unconstrained internal endpoints.
- **Why the global verdict still reads FAIL.** Our fail-closed script audits the whole image, including Amazon's encrypted F2 shell, and never auto-waives vendor IP. Every remaining finding is in `aws_shell_scope`: 26 critical CDC findings, 35 `no_clock` pins and 883 unconstrained internal endpoints (overlapping 883 constant-clock exclusions). None is in our logic. The 8 R1 `CDC-11` fanout warnings from Baseline 1 are gone, cleared by shared-capture reset guards. No waiver was applied.
- **What unlocks next.** On our own R2 ASIC or a customer's silicon there is no AWS shell, so the 35, 883 and 26 shell findings do not exist by construction. **Combo 1 is now on the board (22 December):** it pipelines K2 activation encoding and registers the scratch output. Local replay was byte-exact at **+5.35%** system clocks (12,781,179 → 13,465,465); the routed build closed every user constraint and passed 3/3 physical runs. Hardware took 24.42M cycles against 15.32M ideal-memory ATG cycles, a 1.594× real-memory wait factor.

**Visual / chart spec.** Left: the run table, then a two-bar latency chart drawn to scale (F2 244.411 ms, RTX 4090 BF16 52.277 ms) with the caption "4.68× the time, both excluding staging", and a context strip beneath: "100 MHz · 16 nm · 18.18% LUTs · 0 DSPs · 10 W Vccint vs ~2.5 GHz · 4 nm-class · 450 W rated (vendor spec) · ~25× clock gap". Right: resource cards (0 DSPs `ROUTED`, 10 W Vccint `PHYS`, core setup slack `ROUTED`), a green "R1 core 100% clean" box, an amber "why the global verdict reads FAIL" box that still prints FAIL, and an accent "what unlocks next" box (B=2/B=4, no shell on our own silicon).

**Evidence grade.** `PHYS` (status, tokens, beats, latency, Vccint). `ROUTED` (timing, utilization, signoff counters). `RTL` (hashes, Combo 1 replay). Batching and ASIC clock are **Plan**. FPGA and GPU node, clock and rated power are vendor specs.

**Speaker notes (30 s).** "On a physical F2 board, three fresh reloads gave the same two decisions and the same beat counts on all 32 HBM ports, with zero DSPs. Yes, a 4090 is 4.68 times faster, but that's a 100 megahertz FPGA using under a fifth of its LUTs against a 450-watt GPU clocked about 25 times higher. Batching on this same board is next. Our R1 core is completely clean: every design blocker cleared, zero CDC findings and zero clock findings in our own logic, and our 100 megahertz core now has 0.848 nanoseconds of setup margin. The global verdict says FAIL only because our script audits Amazon's encrypted shell too, and it never waives vendor IP. On our own silicon there is no AWS shell at all."

---

## Slide 6 · The Chip We Are Pursuing (R2 64×4 Log-Native ASIC Tile)

**Title.** The Chip We Are Pursuing: the R2 64×4 Log-Native ASIC Tile

**Takeaway headline.** Close-to-BF16 quality at INT8's energy and byte envelope. In the model, the combined mode uses 1.83× less energy than BF16 at batch 4 (0.85% above INT8) and beats both at batch 1. Pipelining the drain cut k2 idle leakage by 86.51%.

| v2 energy, mJ/token, T=2,048, HBM2, 45 nm SRAM proxy | center8+k2 | INT8 | BF16-input Q14 | vs INT8 | vs BF16-input Q14 |
|---|---:|---:|---:|---:|---:|
| B=1 | **64.4459** | 65.6284 | 122.7610 | **−1.80%** | **−47.50%** |
| B=4 | **18.0703** | 17.9175 | 33.1306 | **+0.85%** | **−45.46%** |

- **The value proposition in one line.** On DeepSeek, center8+k2 sits 7.05×–12.2× closer to BF16 than full INT8 in loss (slide 4), at 1.83×–1.90× less modeled energy and 1.93× fewer off-chip bytes than BF16, and within 0.85% of INT8's energy at B=4.
- **Where Log8 already beats both.** At B=1 the combined mode beats BF16-input Q14 by 1.90× and INT8 by 1.02×, even with the second key byte. One-byte center8 at B=4 (17.3382 mJ/token) beats BF16-input Q14 by 1.91× and INT8 by 1.03×. Its DeepSeek loss is +0.033999 nats/token over BF16, against +0.137449 for full INT8.
- **Why the B=4 gap to INT8 exists.** It is about 0.15 mJ/token, from the second key byte: k2 spends 0.481 mJ/token more on DRAM alone.
- **Batch-4 weight sharing.** 256 direct v1 PEs (64 rows × 4 contexts). One SRAM bank supplies 64 weights per clock to all four contexts. At fixed width, weight reads per token fall to one quarter of B=1.
- **Cluster.** **138** ICGs. One shared 9-bit-address exp2 ROM. Signed 25-bit Q10 residual register. Yosys rejected inferred multiplier and MACC cells in the Log8 cluster and scalar unit.
- **v2 pipelined drain, k2 alone.** Idle leakage **2.411222 → 0.325366 mJ/token (−86.51%)**. Throughput **1.763 → 7.794 tokens/s**. The combined center8+k2 mode reaches 7.790 tokens/s in v2. The revision changed scaling, mapped cells and the issue schedule together. Overlap alone accounts for 0.081015 mJ/token.
- **Quality pilot.** A software mirror of the v2 arithmetic added **+0.005357** nats/token on four DeepSeek openings, two of which exceeded +0.02. Icarus matched **28,672** sampled real QK passes. The decoder itself ran in software.
- **Physical 45 nm SRAM P&R closed (`R2_SRAM_PHYSICAL_PNR.md`, 24 December):** Routed `r2_cluster_v2` (`0 $mul`, `138` ICGs) + **`16 × fakeram45_512x64` (`64 KiB`)** on `1,240 × 1,240 µm` (`1.5376 mm²`) with **`0` DRC**, **`0` antenna**, **`159.19 MHz`** extracted `Fmax` (`+3.7181 ns` setup, `+0.0541 ns` hold, `1` residual max-cap down from `28` pre-ECO), `76.908 mW` issue power (`630,690/630,690` VCD pins), and `19.078 mJ/token` w/ 45 nm LP SRAM (`-42.4%` vs BF16; raw un-sleeped `fakeram45` = `59.377 mJ/token`, proving sleep-gated LP foundry SRAM is mandatory). **Next-gen R3 Complex `Sheet | Flat` PE (`R3_1_PE_PHYSICAL_PNR.md`):** Routed at **`370.76 MHz`**, `0` muls, `0` DRC (`1.487×` smaller / `1.404×` lower Complex-MAC energy vs 4-mul `INT8×2`), extending the same zero-multiplier core beyond LLMs to Complex SSMs, FNO physics, `-62 dB` radar, Beer–Lambert 3DGS/NeRF volumetrics (`8b R3` beats `16b FP16` `2.17×`) and thin-film wave optics.

**Visual / chart spec.** Left: tile dataflow (inline SVG). SRAM bank A/B feed a 64-weight broadcast bus into a 64×4 PE grid (four context columns). Then come quartet capture, the pipelined dual-row drain, the scalers with one shared 9-bit exp2 ROM, and Q16 scratch with the 25-bit residual. Right: the energy table, a value-prop card (1.83×–1.90× vs BF16, 1.93× bytes, center8 1.91× / 1.03×), then before/after bars for k2 only. Both pairs are drawn to scale: idle leakage 2.411222 → 0.325366 and throughput 1.763 → 7.794. The combined 7.790 is noted beside the bars.

**Evidence grade.** `VCD` (cluster power and area) feeding `MODEL` (energy per token). Quality pilot: a CPU software mirror on 4 openings, plus `RTL` sampled transactions. Upside items **Plan**.

**Speaker notes (30 s).** "R2 is the chip we want to build. Four contexts share every weight read. Pipelining the drain cut k2 idle leakage 86.51 percent. The result: DeepSeek quality 7 to 12 times closer to BF16 than INT8, at 1.83 times less modeled energy than BF16 and within 0.85 percent of INT8 at batch 4. At batch 1 we beat both, and one-byte center8 beats both at batch 4. Per-layer k2 and Log8-aware fine-tuning are the next levers. This is pre-layout and zero-delay, and routing with real SRAM macros is the next test."

---

## Slide 7 · Scaling to 70B & 671B (Multi-Chip R2 Fabric)

**Title.** Scaling to 70B & 671B: the Multi-Chip R2 Fabric (NVLink / UCIe, modeled)

**Takeaway headline.** In the fabric model, 70B on eight chips costs 45.29% less energy than BF16 and 1.60% less than the INT8/FP8 proxy. Throughput trails both, and the model shows where to fix it. Software Q10 sharding matched 18,432 DeepSeek-1.5B layer-14 outputs at each of TP 2, 4 and 8.

**Above the table: separate serial-drain model (v1 activity, 18 clocks per drain, not the slide 6 pipelined schedule), ideal NVLink4 ring, aggregate throughput, B=4, T=2,048.**

| Scenario, center8+k2 | Chips | tokens/s | mJ/token | vs INT8/FP8 proxy | vs BF16 |
|---|---:|---:|---:|---:|---:|
| Llama 3 70B, ring TP | 8 | **27.45** | **844.50** | **−1.60%** | **−45.29%** |
| Llama 3 8B, TP | 8 | 96.36 | 116.37 | +0.40% | −40.43% |
| DeepSeek-R1 1.5B, TP | 8 | 170.90 | 41.75 | +2.45% | −33.68% |

- **Throughput.** At 70B on 8 chips, INT8 reaches 30.70 tokens/s and BF16 29.20. We are slower than both in this serial-drain model. The pipelined v2 drain on slide 6 raised single-tile k2 throughput 4.42×, and it has not been carried into the fabric model yet.
- **671B energy, at 64 chips** (where BF16 fits): 6720.43 mJ/token, −11.41% vs the INT8/FP8 proxy and −29.75% vs BF16, at 5.07 tokens/s (INT8 5.10, BF16 5.93).
- **671B capacity, a separate result.** At least **10** chips at 80 GB each (INT8 9, BF16 18). This assumes expanded attention heads and no HBM workspace. At 16 chips, balanced EP gives 13.90 tokens/s against 5.90 for TP.
- **Sharding** (`BITEXACT`). Software Q10 sharding matched 18,432 DeepSeek-1.5B layer-14 outputs at each of TP 2, 4 and 8, with 0 differing bits. This covers the proposed Q10 arithmetic, not the existing Q14 RTL. There is no quality result for Q10 products.
- **Modeled links.** UCIe 500 GB/s at 0.5 pJ/bit. NVLink4 450 GB/s and NVLink5 900 GB/s at 3 pJ/bit. InfiniBand NDR 50 GB/s. FP8 is an INT8-layout proxy.

**Visual / chart spec.** Left: the 8-chip table under the model disclosure banner, then mJ/token bars (center8+k2, INT8/FP8, BF16) for 70B at 8 chips. The V3 64-chip bars sit in a separately titled panel, and tokens/s is printed beside each bar. Right: a plain 8-chip ring labelled "modeled ring". The "0 differing bits · software check" badge goes in its own card under the ring, not on it.

**Evidence grade.** `MODEL` (all throughput, energy and capacity). `BITEXACT` (sharding check only).

**Speaker notes (30 s).** "This is a separate analytic model, and it still uses the serial-drain activity, not slide 6's pipelined schedule. In it, 70B on eight chips uses 45.29 percent less energy than BF16 and slightly less than the INT8 proxy. It's slower than both today, and carrying the pipelined drain into the fabric is the obvious next step. 671B fits in ten chips if heads are expanded and no workspace is reserved. And sharding is exact: 18,432 real outputs at each TP size, with zero differing bits."

---

## Slide 8 · First Fabricated Silicon (Submitted on Tiny Tapeout IHP 27a + Green SKY130 CI)

**Title.** First Fabricated Silicon: Submitted on Tiny Tapeout IHP 27a (`50 MHz`, `0 $mul`) + Green SKY130 CI

**Takeaway headline.** Our exact zero-multiplier `pe.sv` passed 100% green official shuttle CI on both IHP SG13CMOS5L (`50 MHz`, `10/10` KLayout DRC, `0.460 mW`) and SKY130 (`25 MHz`, `19/19` precheck) and is **submitted on Tiny Tapeout IHP 27a** (closes 8 March 2027), with an RP2040 bring-up kit ready for bench return.

| Check | Tiny Tapeout IHP 27a (**Submitted**) | Tiny Tapeout SKY 27a (CI Verified) | Grade |
|---|---|---|---|
| Top module / Process | `tt_um_kartar_r1_log8` / `ihp-sg13cmos5l` (`130 nm`, `202 × 155 µm`) | `tt_um_r1_log8_reuse` / `sky130A` (`161 × 111.52 µm`) | Official CI |
| Signed-off clock / worst setup & hold | **`50 MHz` (`20 ns`)** / **`+5.121 ns`** (`67.2 MHz` ceiling) / `+0.142 ns` | **`25 MHz` (`40 ns`)** / `+6.973 ns` / `+0.120 ns` | Official CI |
| Cells / Utilization / Multipliers | `3,169` cells (`28,941.5 µm²`, `77.83%`) / **`0 $mul`** | `2,490` cells (`16,493.3 µm²`) / **`0 $mul`** | Official CI |
| Power / Precheck / Gate-level sim | **`0.460 mW`** (`0.57 µW` leak, `~217 GOPS/W`) / **`10/10` KLayout DRC** / `gl_test` PASS | `0.264 mW` / **`19/19` Magic+KLayout** / `gl_test` PASS | Official CI |
| Tiny LLM & DeepSeek pin-level replay | All **64** logits identical (`6, 4, 1, 2`); DeepSeek `8×128` slice **0 differing bits** | Same RTL + `rp2040_ihp27a_bringup.py` ready | `RTL` |

- **Why it matters.** Official shuttle CI retired the "local PnR only" caveat completely. Tile space is assigned on IHP 27a and the revision is submitted; physical fabrication and RP2040 bench bring-up follow shuttle delivery.
- **Why it is Log8-only.** It proves multiplier-free arithmetic and pins on fabricated CMOS. Same-die Log8 vs INT8 energy comes from the paired 1×2 die next (pre-layout estimates: 64-dot reuse `347.99367` vs Log8-only `245.11549` pJ/dot; 128-dot paired Log8 `417.57` vs INT8 `408.67` pJ/dot, `+2.18%`), followed by the R2 MPW.
- **Remaining steps:** Fabrication, packaging, and RP2040 bench bring-up on returned IHP 27a silicon (host RMSNorm, RoPE, attention and SwiGLU run in Python on this 1×1 tile).

**Visual / chart spec.** Left: the checks table. Right: a 161 × 111.52 µm outline with two Log8 lane blocks and four weight registers, labelled "Log8-only". Below it, a stepping-stone strip (Tiny Tapeout → paired Log8/INT8 die → R2 MPW), a two-row energy panel that keeps the 64-dot reuse comparison and the 128-dot paired comparison apart, then an amber "remaining steps" box.

**Evidence grade.** `PNR` (layout, DRC, LVS, timing, energy replays). `RTL` (pin-level Icarus). Tool checks are not an official precheck. Fabrication and bench demo are **Plan**.

**Speaker notes (30 s).** "This is our first step onto real CMOS. It's a low-cost shared shuttle that puts the exact PE we ran in RTL onto fabricated SKY130. Locally the layout is clean, and through the chip's pins in simulation it reproduces a tiny LLM's linear maps and a real DeepSeek slice with zero differing bits. When chips come back, that becomes a live demo. It's Log8-only by design. The Log8-versus-INT8 energy answer comes from the paired die that follows, and then the R2 MPW."

---

## Slide 9 · What We Learned When Real Data Reversed the Result

**Title.** What We Learned When Real Data Reversed the Result

**Takeaway headline.** The Log8 v2 cutoff PE looked better on uniform data and worse on real DeepSeek data, so R2 keeps the direct v1 PE. We close every line with a recorded verdict, so capital follows evidence.

**The reversal.** The cutoff/octave-bucket PE was meant to save 20–30% area and at least 25% energy against INT8. It saved 7.168% area and was −3.143% on uniform data, but used **+1.653% estimated energy vs INT8 on the real DeepSeek tile**. Cutoff 80 raised projection loss on all three checkpoints. **R2 therefore instantiates 256 direct v1 PEs that keep every Q14 term.**

| Line | Verdict | Evidence that decided it |
|---|---|---|
| Log8 v2 cutoff PE | **Stopped** | +1.653% vs INT8 on real data, higher loss on all three models |
| Graphics renderer | **Stopped** | An independent direct FP32 shader had lower p95 latency in every trajectory (380 frame pairs) |
| Translinear analog | **Paused** | A direct one-cell-per-gate design lost to digital on all four comparisons |
| Phase 0 bug-finding study | **Inconclusive** | 3 of 35 bug/fix pairs admitted where 10 were required. No recall claim |
| EML-4S "21.9% fewer forces" / Covering lift overcount | **Corrected** | Errata E-001 to E-007 are public (`E-007`: 600-probe audit trimmed covering lift from 671 to 668/675 = 98.96%). Triangle rasterization (`85.97%` cracks) & strict `2.0×` R3-1 PE gate (`1.487×` real silicon) both recorded honestly |

- **Next: independent replication.** Every result so far was produced under my direction. This round funds a second operator who reproduces a pinned build from our runbooks, so results count as independently replicated.

**Visual / chart spec.** Top: a uniform-vs-real reversal callout for the cutoff PE (−3.143% uniform, +1.653% real) with an arrow to "R2 keeps direct v1 PEs". Bottom: a five-row verdict table with colour-coded verdict chips (stopped red, paused amber, inconclusive grey, withdrawn violet).

**Evidence grade.** `VCD` (cutoff PE energy and area), `CPU` (loss), kill-test reports for the rest. Replication hire **Plan**.

**Speaker notes (30 s).** "This is the slide on judgment. The cutoff PE saved area and looked fine on uniform data. On real DeepSeek data it cost energy and raised loss on every model, so R2 keeps the plain v1 PE. Every line we open ends with a verdict: stopped, paused, inconclusive or withdrawn. That's how we'll spend your money. The next step for credibility is replication: a second engineer rebuilding a pinned result from our runbooks."

---

## Slide 10 · Commercial Wedge & Hand-Built Distribution

**Title.** Commercial Wedge: EML Certify, Distribution Built by Hand

**Takeaway headline.** One buyer, one kernel pair, five business days, USD 4,000 proposed. Certify is a self-funding wedge that earns early revenue and warm introductions to the silicon design partners R2 needs.

| | EML Certify |
|---|---|
| **Buyer** | The release owner for one kernel change (activation, softmax, normalization or quantized GEMM) |
| **Scope** | One kernel pair, five business days. GO / NO-GO with a reproducible counterexample / UNRESOLVED, plus a CI gate |
| **Price** | USD 4,000, 50% at kickoff and 50% at acceptance. **Proposed**, to be validated by the first deposits |
| **Evidence we can show** | Arb-certified GELU bound [0.00047323, 0.00048027] on [−6, 6] (`CERTIFIED_ARB_256B`). Hard-sigmoid NO-GO at −1.95703125. Saved pilot timings are CPU-only |
| **Status** | Pre-revenue. First audits launching now |

**Why pre-revenue.** We built the physical FPGA run and the formal proofs first, because those are what make a precision audit credible. That technical authority now turns into hand-built Certify audits, then CI gates, then silicon design partners.

**30-day targets (not results):** 30 contacts → 12 replies → 10 teardowns → 6 calls → **3 deposited scopes**. If achieved, that is USD 12,000 contracted and USD 6,000 in kickoff cash.

**Two parallel goals, tracked separately from the funnel:**
- one CI-gate request from a delivered audit;
- one silicon-architect NDA conversation, which counts only if the architect supplies a workload, a power envelope and a decision date.

- **The hook.** A free 15-minute teardown of one public kernel, sent privately to its maintainers first.
- **Where prospects come from.** Public kernel changes in vLLM, SGLang, TensorRT-LLM, FlashInfer, PyTorch Inductor, Triton and llama.cpp.
- **Kill signal.** Fewer than 2 discovery calls from 20 teardown-first contacts by day 21.

**Visual / chart spec.** Top: a five-stage funnel ending at "3 deposited scopes", labelled "30-day targets". Middle: the single Certify offer card with a "pre-revenue · launching" status. Bottom: two separate goal pills (CI request; architect NDA with workload, envelope and date). No other product cards appear here; Safety Foundry and Integrators move to the appendix, slide 13.

**Evidence grade.** **Proposed / Target.** GELU enclosure `CERTIFIED_ARB_256B`.

**Speaker notes (30 s).** "One product, one buyer. A kernel release owner gets a five-day audit of one change, proposed at USD 4,000. We're pre-revenue because we shipped the board run and the proofs first, and that's what makes the audit credible. I source prospects from public kernel changes and open with a private teardown. The 30-day target is three deposited scopes, USD 12,000 contracted. Every audit puts us in front of a team with a live precision decision, and some of those teams build silicon."

---

## Slide 11 · Market Potential & Strategic Exits

**Title.** Market Potential & Strategic Exits

**Takeaway headline.** The silicon case rests on bytes and joules per token: 1.93× fewer bytes than BF16, and today the combined mode beats INT8 at batch 1. We size the market by the programs we can reach, not by industry joules.

**What the structure shows** (B=4, T=2,048, HBM2, 45 nm SRAM proxy, `MODEL`):
- **Bytes.** center8+k2 moves 432,285,696 off-chip bytes per token against 832,370,688 for BF16. Half the *weight* bytes is not half the total traffic.
- **Joules.** center8+k2 costs 18.0703 mJ/token against 33.1306 for BF16-input Q14 and 17.9175 for INT8.
- 7B/8B held-out quality (`Qwen2.5-7B` & `Llama-3.1-8B`) is now verified (`HELDOUT_REAL`, Gate T1-2 `PASS` + `fresh_untouched_48`); 70B scale and measured MPW silicon are the next gates (slide 12).

**How we size the opportunity.**

> **Revenue = reachable programs × expected wins × integration fee + shipped licensed units × royalty**

| Input | Value | Status |
|---|---|---|
| Reachable inference-silicon and FPGA programs | Unknown | To be measured through design-partner conversations |
| Expected win rate | Unknown | Needs held-out equal-quality data first |
| Integration fee per win | Unknown | No priced evaluation kit exists |
| Licensed units shipped × royalty | Unknown | Needs MPW data and a licence term |
| **Year-1 assumed audit billings** | **USD 40,000** (10 × USD 4,000 proposed) | Assumption. No CI licences or silicon fees are assumed in Year 1 |

**Exit logic.** A strategic buyer pays for one of two things: lower energy per token at equal quality, or verified numerical correctness in its release flow. The named-buyer classes are in the [Q&A](VC_DILIGENCE_QA_AND_STORYLINE.md#4--what-is-their-exit).

**Visual / chart spec.** Left: two structural bar pairs (bytes/token and mJ/token, BF16 vs center8+k2, with INT8 marked on the energy pair). Centre: the sizing formula in a large monospace block, with its input table showing "Unknown" in grey. Right: a short Year-1 card (USD 40,000 assumed audit billings) and a two-line exit-logic card. No TAM box, no IPO timeline, no acquirer logos.

**Evidence grade.** Structural numbers `MODEL` / `VCD`. Revenue inputs **Unknown** or **Assumption**.

**Speaker notes (30 s).** "We won't size this from industry joules. The structure is almost half the bytes of BF16 and, at batch 4, 45.46 percent fewer modeled joules, close to INT8. So our market model is the programs we can reach, times wins, times an integration fee, plus licensed units times a royalty. Each input gets measured through design-partner conversations. Year one is audit billings: ten audits would bring in USD 40,000. That is an assumption."

---

## Slide 12 · Execution Roadmap & Path to Real Silicon

**Title.** Execution Roadmap & Path to Real Silicon

**Takeaway headline.** This round funds the path to real silicon. EML Certify runs alongside as our self-funding commercial wedge. Each stage has an exit test, and we stop any use case that fails it.

**Funded by this ask: the path to real silicon (Plan).**

| # | Track | What it proves | Exit test (gate) |
|---:|---|---|---|
| 1 | **First fabricated CMOS (IHP 27a submitted).** Bring up returned IHP 27a `50 MHz` die (`tt_um_kartar_r1_log8`), then tape out the **separate paired** Log8/INT8 die | Real bench mW and pJ/dot, Log8 against INT8 on the same die | Returned IHP 27a RP2040 bring-up (`0` bit errors). Measured energy per dot, Log8 vs INT8, same die |
| 2 | **70B scale & native kernel closure.** Extend passed 7B/8B `SmoothLog8` + `Log8-LoRA` (Gate T1-2 `PASS`, `fresh_untouched_48` verified) to 70B and full-block RTL | Quality at 70B scale and production generation benchmarks | Pre-registered 70B evaluation under partner NLL & reasoning budget; matched full-block RTL |
| 3 | **Sustained board energy & `B=4` on F2.** Build on physical `B=1` & `B=2` (`agfi-047528b7765ee181a`, 3/3 board PASS, `83.9 ms/dec`, `1.46×` speedup, `9 W` Vccint) to measure sustained-decode board J/token and `B=4` | Joules per token on hardware, and throughput per weight pass | Sustained-decode board J/token measurement, `B=4` build, and vendor reset review |
| 4 | **R2/R3 MPW test chip.** `64×4` tile (`159.19 MHz` 45 nm SRAM P&R closed) + R3 `Sheet \| Flat` complex PE (`370.76 MHz` routed) with commercial low-leakage foundry SRAM | Physical mJ/token against BF16 and INT8, the basis for IP licensing or a fabless product | Measured **block** energy per dot at equal arithmetic with sleep-gated LP SRAM. Partner J/token via instrumented system |

| Window | Milestones on the silicon path |
|---|---|
| **Completed (22–24 Dec)** | F2 `B=1` (3/3) & **`B=2` (3/3 physical board runs, `83.9 ms/dec`, `1.46×`, `9 W`)** · IHP 27a `50 MHz` **submitted** (`10/10` DRC) + SKY130 `19/19` CI · 7B/8B Gate T1-2 `PASS` + `fresh_untouched_48` + GSM8K · R2 `159.19 MHz` SRAM P&R & R3-1 `370.76 MHz` PE P&R |
| **0–6 months** | Sustained F2 board J/token · RP2040 bring-up of returned IHP 27a silicon · Paired Log8/INT8 shuttle design & submission · 70B `Log8-LoRA` validation |
| **6–12 months** | Same-die Log8 vs INT8 bench power characterization · F2 `B=4` sustained decode · R2+R3 MPW tapeout prep with commercial LP foundry SRAM PDK |
| **12–24 months** | MPW test chip with R2 `64×4` tile, pipelined drain, LP foundry SRAM & R3 complex `Sheet \| Flat` mode |
| **24–36 months** | IP licence or fabless product, decided by MPW data. Gate: a reproducible system-level advantage on a partner's workload |

**Running in parallel, self-funding (not what this ask funds).** EML Certify: 3 deposited scopes, then 10 audits, then CI gates. Gate: a paid repeat or CI renewal from at least 2 buyers. It earns early revenue and brings warm design-partner introductions for tracks 2 and 4.

**The ask.** Costed against real vendor quotes in [VENDOR_QUOTES_AND_ASK_BUDGET.md](VENDOR_QUOTES_AND_ASK_BUDGET.md) and [ANTLER_INDIA_OUTREACH_BRIEF.md](ANTLER_INDIA_OUTREACH_BRIEF.md) (tranche-gated pre-seed / Antler India fit).

| Component | Status |
|---|---|
| Amount, months of runway, hires and roles | Costed in [VENDOR_QUOTES_AND_ASK_BUDGET.md](VENDOR_QUOTES_AND_ASK_BUDGET.md) (adds a second replication engineer + shuttle/MPW/compute) |
| Vendor quotes (Tiny Tapeout IHP 27a, paired shuttle, MPW, F2/GPU) | Collected & itemized in budget ledger (IHP 27a already submitted) |
| Contingency & stop triggers | Fixed stops: same-die paired Log8/INT8 energy parity gate; 70B partner budget; Certify day-21 funnel kill signal |

**Decision we ask for.** Fund the path to real silicon, released tranche by tranche as each gate passes.

**Visual / chart spec.** Top: four "funded by this ask" track cards in the accent colour, each with its gate beneath. Middle: a horizontal five-window timeline with diamond gates. A thin grey band below it, labelled "parallel · self-funding", carries EML Certify. Bottom: "The ask" table and a bold decision line. This is the last presented slide.

**Evidence grade.** **Plan.** No milestone on this slide is achieved yet.

**Speaker notes (30 s).** "Here's what your money does. It funds the path to real silicon: first fabricated CMOS on a Tiny Tapeout shuttle, then a paired Log8-versus-INT8 die with real bench measurements. In parallel, held-out 7B-plus validation and Log8-aware fine-tuning to retire the quality risk, and board joules per token plus batching on F2. Then an R2 MPW test chip with real SRAM. Certify runs alongside as a self-funding wedge. We release each tranche only when its gate passes, and I'll bring the costed amount and runway to the next meeting."

---

## Slide 13 · Appendix · Verified Metrics & Source Ledger

**Title.** Appendix · Verified Metrics & Source Ledger

**Takeaway headline.** Every number, its conditions, its grade and the report it comes from.

| Area | Number | Grade | Report |
|---|---|---|---|
| F2 board | 3/3 reloads, status `0x2f`, tokens `692 151649`, 96,672,352 beats | `PHYS` | [R1_DIRECT32_LOG8_V2](../research/R1_DIRECT32_LOG8_V2.md) |
| F2 latency | 244.411 ms vs 52.277 ms BF16 RTX 4090, both B=1 excluding staging: 4.68× the time (Baseline 1, 21 December: 237.985 ms) | `PHYS` | [R1_DIRECT32_LOG8_V2](../research/R1_DIRECT32_LOG8_V2.md), [R1_CLOUD](../research/R1_CLOUD.md) |
| F2 resources | 0 DSPs · 236,992 LUTs (18.18%) · 10 W avg / 12 W max Vccint | `ROUTED`, `PHYS` | [R1_DIRECT32_LOG8_V2](../research/R1_DIRECT32_LOG8_V2.md) |
| F2 signoff | WNS +0.042 ns · WHS +0.010 ns · core setup +0.848 ns (Baseline 1: +0.017 ns) · 4/4 R1 design blockers cleared · `r1_scope`: 0 critical CDC, clock 0/0/0 · Global FAIL on `aws_shell_scope` only: 26 CDC, 35 `no_clock`, 883 unconstrained endpoints | `ROUTED` | [R1_DIRECT32_LOG8_V2](../research/R1_DIRECT32_LOG8_V2.md), [R1_F2_MORNING_RUNBOOK](../research/R1_F2_MORNING_RUNBOOK.md) |
| Lean | 167 modules · 5,262 declarations · 4,793 theorems · 0 violations · 13/13 bilinear (335 → 197) | `LEAN` | [paper §2.3](../paper/ZERO_MULTIPLIER_LOG8_TRANSFORMERS.md) |
| Projections | Log8-Q14 − INT8-Q14, DeepSeek / SmolLM2 / Pythia: −0.05370 / −0.04875 / −0.02374 nats/token | `CPU` | [R1_Q14_MULTI_MODEL](../research/R1_Q14_MULTI_MODEL.md) |
| Q20 full block | center8+k2 − BF16, same order: +0.019492 / +0.076487 / +0.030920 · INT8: +0.137449 / +0.136272 / +0.159764 | `CPU` | [R1_FULL_BLOCK_LOG8_64DOC](../research/R1_FULL_BLOCK_LOG8_64DOC.md) |
| Correct next tokens of 8,192 | BF16 / Log8 / INT8 · DeepSeek 2,556 / 2,556–2,561 / 2,443 · Pythia 3,216 / 3,227 / 3,068 · SmolLM2 3,607 / 3,562 / 3,486 | `CPU` | [R1_FULL_BLOCK_LOG8_64DOC](../research/R1_FULL_BLOCK_LOG8_64DOC.md) |
| Pilot | Full one-byte Log8 +0.46265 vs BF16 · 7.05× and 12.2× closer than INT8 on DeepSeek | `CPU` | [R1_FULL_BLOCK_LOG8](../research/R1_FULL_BLOCK_LOG8.md) |
| R2 v2 energy | B=4: 18.0703 mJ/token, −45.46% vs BF16-input Q14, +0.85% vs INT8 · B=1: −1.80% vs INT8, −47.50% vs BF16-input Q14 | `VCD` → `MODEL` | [R2_SILICON_ARCHITECTURE](../research/R2_SILICON_ARCHITECTURE.md) |
| R2 ratios | c8+k2 vs BF16: 1.83× (B=4), 1.90× (B=1) · bytes 1.93× · center8 B=4: 1.91× vs BF16, 1.03× vs INT8 · cluster vs INT8: 1.20× area, 1.21× issue power | `VCD` → `MODEL` | [R2_SILICON_ARCHITECTURE](../research/R2_SILICON_ARCHITECTURE.md) |
| R2 drain, k2 only | 2.411222 → 0.325366 mJ/token (−86.51%) · 1.763 → 7.794 tokens/s · combined 7.790 · 138 ICGs | `VCD` → `MODEL` | [R2_SILICON_ARCHITECTURE](../research/R2_SILICON_ARCHITECTURE.md) |
| R2 quality | +0.005357 nats/token (software mirror, 4 openings) · 28,672 Icarus-matched QK passes | CPU mirror, `RTL` | [R2_SILICON_ARCHITECTURE](../research/R2_SILICON_ARCHITECTURE.md) |
| Fabric | Serial-drain model. 70B: 27.45 tokens/s, 844.50 mJ/token, −45.29% vs BF16, −1.60% vs INT8/FP8 proxy (FP8 = INT8 layout) · V3: ≥ 10 chips | `MODEL` | [R2_MULTI_CHIP_FABRIC](../research/R2_MULTI_CHIP_FABRIC.md) |
| Sharding | 18,432 outputs at each of TP = 2, 4, 8, 0 differing bits (Q10, software) | `BITEXACT` | [R2_MULTI_CHIP_FABRIC](../research/R2_MULTI_CHIP_FABRIC.md) |
| F2 B=2 physical | **3/3 `f2.6xlarge` reloads (`agfi-047528b7765ee181a`)**: status `0x2f`, Ctx0 `692 151649` + Ctx1 `92 609` (4 dec), `96,672,352` beats, **`335.676 ms`** median (`83.9 ms/dec`, `11.92 dec/s`, **`1.46×`** vs B=1, `3.21×` vs RTX 4090/dec), `9 W` avg / `13 W` max Vccint · Routed WNS +0.038 ns, 241 RAMB36, 0 R1 DSPs/CDCs | `PHYS`, `ROUTED` | [R1_DIRECT32_LOG8_V2_B2](../research/R1_DIRECT32_LOG8_V2_B2.md) |
| 7B/8B held-out & fresh-48 | Gate T1-2 `PASS` (`Qwen2.5-7B` `Log8-LoRA` +0.003061, Holm +0.017386) · `fresh_untouched_48`: Qwen +0.003265 (25.1× < SmoothQuant), Llama +0.004738 (2.84× < FP8-E4M3) · Llama GSM8K `SmoothLog8` 34/50 (68.0%) vs FP8 27/50 (54.0%) | `HELDOUT_REAL` | [LOG8_7B_HELDOUT_RESULTS](../research/LOG8_7B_HELDOUT_RESULTS.md), [LOG8_7B_BASELINES_AND_FRESH_EVAL](../research/LOG8_7B_BASELINES_AND_FRESH_EVAL.md) |
| R2 + R3 45 nm P&R | R2 `64×4` + 64 KiB SRAM: 159.19 MHz, 0 DRC, 19.078 mJ/token (LP SRAM) · R3 `Sheet \| Flat` PE: 370.76 MHz, 0 DRC, 1.487× smaller / 1.404× lower Complex-MAC energy vs 4-mul INT8×2 | `PNR` | [R2_SRAM_PHYSICAL_PNR](../research/R2_SRAM_PHYSICAL_PNR.md), [R3_1_PE_PHYSICAL_PNR](../research/R3_1_PE_PHYSICAL_PNR.md) |
| Covering & E-007 | `EML.Covering` (`0` `sorry`, axioms `{propext, Classical.choice, Quot.sound}`) · 668/675 (98.96%) non-global laws probe-true (7 confirmed counterexamples, `E-007`) | `LEAN`, `CPU` | [COVERING_LAWBOOK_LIFT](../research/COVERING_LAWBOOK_LIFT.md), [ERRATA](../../ERRATA.md) |
| IHP 27a + SKY130 | **IHP 27a submitted**: 50 MHz (+5.121 ns), 0.460 mW, 10/10 DRC, 0 `$mul`, `gl_test` PASS · SKY130 CI: 25 MHz (+6.973 ns), 19/19 precheck, `gl_test` PASS | Official CI · `RTL` | [TT_IHP27A_SUBMISSION](../research/TT_IHP27A_SUBMISSION.md), [TT_SKY130_SUBMISSION](../research/TT_SKY130_SUBMISSION.md) |
| Commercial | USD 4,000 proposed · pre-revenue · first audits launching | Proposed | [OUTREACH_AND_SOW](../../EML-based%20Products/eml-certify/OUTREACH_AND_SOW.md) |

**Evidence grade matrix.**

| Claim | `PHYS` | `ROUTED` | `LEAN` | `CPU` | `RTL` | `VCD` | `MODEL` | `BITEXACT` | `PNR` |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| F2 tokens, beats, latency, Vccint | ● | | | | | | | | |
| F2 timing, LUTs, DSPs, signoff | | ● | | | | | | | |
| EML library, bilinear kernels | | | ● | | | | | | |
| Log8 PE correctness, layer and logit hashes | | | | | ● | | | | |
| Projection and full-block NLL, correct counts | | | | ● | | | | | |
| R2 cluster area and mW | | | | | | ● | | | |
| R2 mJ/token, tokens/s | | | | | | ● | ● | | |
| 70B / 671B energy, capacity | | | | | | | ● | | |
| Q10 sharding | | | | | | | | ● | |
| SKY130 layout, DRC, LVS, slack | | | | | | | | | ● |
| TT pin-level LLM and slice | | | | | ● | | | | |

**Other products (not part of this raise).** *Safety Foundry*: proof-carrying C99 headers, with 18 Lean theorems in its demo kernels and fail-closed `SF_STRICT_BOX`. *Integrators*: one measured 1.47× wall-clock win at one tolerance.

**Never claimed:** returned fabricated chip (IHP 27a submitted, awaiting foundry fab) · measured board energy per token · 70B+ model tested · measured multi-chip system · revenue · bug-detection recall · novelty of key centering (literature check pending).

**Visual / chart spec.** Two panels: the numbers table with a report link on every row, and the dot matrix. A red "never claimed" bar sits at the bottom.

**Evidence grade.** Per row as tabled.

**Speaker notes (30 s, appendix).** "If you want to check any number, the report is in the right-hand column. The grade is next to it, and so is the condition: batch size, model order, Q20, the INT8 proxy for FP8, and k2 alone for the drain. And here is what we've never claimed: no returned fabricated chip yet (our IHP 27a shuttle is submitted and awaiting fab), no measured board energy per token yet, no 70B model tested yet, and no revenue yet. Those are the gates this round funds."

---

## Sources

[R1_DIRECT32_LOG8_V2.md](../research/R1_DIRECT32_LOG8_V2.md) · [R1_CLOUD.md](../research/R1_CLOUD.md) · [R1_F2_MORNING_RUNBOOK.md](../research/R1_F2_MORNING_RUNBOOK.md) · [R1_DIRECT32.md](../research/R1_DIRECT32.md) · [R2_SILICON_ARCHITECTURE.md](../research/R2_SILICON_ARCHITECTURE.md) and [JSON](../research/R2_SILICON_ARCHITECTURE.json) (`v2.system`, `v2.sweep`) · [R2_MULTI_CHIP_FABRIC.md](../research/R2_MULTI_CHIP_FABRIC.md) · [TT_SKY130_SUBMISSION.md](../research/TT_SKY130_SUBMISSION.md) · [R1_CHIP_LOG8_REUSE.md](../research/R1_CHIP_LOG8_REUSE.md) · [R1_Q14_MULTI_MODEL.md](../research/R1_Q14_MULTI_MODEL.md) · [R1_FULL_BLOCK_LOG8_64DOC.md](../research/R1_FULL_BLOCK_LOG8_64DOC.md) · [R1_FULL_BLOCK_LOG8.md](../research/R1_FULL_BLOCK_LOG8.md) · [GRAPHICS_KILLTEST.md](../research/GRAPHICS_KILLTEST.md) · [R1_ARRAY_V2_LOG_NATIVE.md](../research/R1_ARRAY_V2_LOG_NATIVE.md) · [COMMERCIAL_OUTREACH_PLAYBOOK.md](../commercial/COMMERCIAL_OUTREACH_PLAYBOOK.md) · [OUTREACH_AND_SOW.md](../../EML-based%20Products/eml-certify/OUTREACH_AND_SOW.md) · [Safety Foundry brief](../../EML-based%20Products/eml-safety-foundry/CUSTOMER_BRIEF.md) · [ERRATA.md](../../ERRATA.md) · [TRUST_BOUNDARY.md](../../TRUST_BOUNDARY.md) · Vendor specs: AMD Virtex UltraScale+ HBM (VU47P) and NVIDIA GeForce RTX 4090 product pages
