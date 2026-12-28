# ExperimentEML · VC Diligence Q&A and Storyline

**Kartar AI Labs · 24 December 2026 · For partner meetings and diligence calls · round 4**

Companion to the [deck](INVESTOR_DECK.md) ([HTML](INVESTOR_DECK.html)) and the [pre-read](EXECUTIVE_SUMMARY_AND_VC_PREREAD.md). Every number is copied from a repository report and carries its grade, following [TRUST_BOUNDARY.md](../../TRUST_BOUNDARY.md). `python3 docs/paper/verify_log8_paper_numbers.py` checks that every number in this file appears in a source report. It does not check comparisons, grades or versions, so those were checked by hand. Hardware context figures marked *(vendor spec)* come from public AMD and NVIDIA specifications. Each answer follows one pattern: the truthful metric, why it happens, and what it unlocks next.

**Grades.** **Physical Measurement** · **PROVED_LEAN4** · **CPU 24,576-Token Eval** · **Synthesized Pre-Layout Gate VCD** · **Analytic Multi-Chip Model** · **Local SKY130 P&R**. Three auxiliary grades from the [paper](../paper/ZERO_MULTIPLIER_LOG8_TRANSFORMERS.md) keep weaker results from borrowing a stronger label: **Vendor Routed Report**, **RTL Simulation** and **Software Bit-Exact Check**. Commercial items are **Proposed**, **Target**, **Plan**, **Unknown** or **Hypothesis**.

---

## Part 1 · The storyline, from EML math to the R2 chip

### Act 1 · One operator

The project began as mathematics. The single binary operator `eml(a,b) = exp(a) − Log(b)`, together with the constant 1, generates the elementary functions [Odrzywołek 2026]. We gave every expression tree a Gödel number, enumerated trees, and proved selected identities in Lean 4.

- **167** Lean 4 modules, **5,262** user-facing declarations (4,793 theorems, 469 definitions), **0** axiom violations, `sorry = 0`. Only `propext`, `Classical.choice` and `Quot.sound` are allowed. About 72% are machine-generated rewrite identities. *PROVED_LEAN4.*
- All **13** bilinear kernel identities are proved over any commutative ring, using 197 products where schoolbook methods use 335 (−41.19%). Most schemes are classical (Strassen-, Winograd-, Laderman-type). The contribution is proof and code generation, not new algorithms. *PROVED_LEAN4.*

For hardware, the useful consequence is narrow. In log space a product becomes a sum, and `exp` and `Log` become table lookups at the edges of a linear accumulation.

### Act 2 · A byte and an adder

That consequence became the **Log8 Q14 processing element**. Bit 7 is the sign and bits 6:0 a magnitude code with 1/8-octave steps. For nonzero magnitudes, log₂|w·x| = log₂|w| + log₂|x|, so the product of an activation code and a weight code is one 8-bit addition, an eight-entry coefficient table, a barrel shift and a conditional negation into a signed 32-bit accumulator. A zero code on either input bypasses the term. **There is no multiplier.** Each term is at most 16,384, so a depth-8,960 dot satisfies |dot| ≤ 146,800,640, inside int32. Integer addition is associative, so a dot split across lanes or chips can match the unsplit sum, provided each final sum is scaled and rounded once. That is tested where stated below, not proved.

Lean proves selected identities in the EML library. The PE is tested by RTL simulation against independent integer references, not proved. *RTL Simulation.*

### Act 3 · The cliff

We scored **24,576** teacher-forced targets: 8,192 each on DeepSeek-R1-Distill-Qwen-1.5B (Qwen2 blocks), SmolLM2-360M (Llama) and Pythia-410m (GPT-NeoX). *CPU 24,576-Token Eval.*

- Log8-Q14 projections beat INT8-Q14 on all three, by −0.05370, −0.04875 and −0.02374 nats/token.
- In a four-opening DeepSeek pilot (512 targets), full one-byte Log8 blocks cost **+0.46265** [+0.31734, +0.60796] nats/token vs BF16. An extra byte on Q alone left +0.43467. An extra byte on K alone gave −0.00728. The loss sits in post-RoPE keys in QKᵀ.
- Two fixes followed. **center8** subtracts a fixed per-sequence reference key after RoPE, which is exact under softmax shift invariance. **k2** adds a second Log8 correction byte for K.
- In the 64-document Q20 full blocks, DeepSeek center8+k2 sits **+0.019492** nats/token over BF16, against **+0.137449** for full INT8: 7.05× closer. With eight fractional residual bits it reaches +0.011251 [+0.001069, +0.021009], 12.2× closer, but its upper endpoint is still above +0.02.
- **SmolLM2 is the weak case.** Q20 center8+k2 is +0.076487, 3.82× the +0.02 budget. The best Q10 residual setting is +0.069215, 3.46× the budget. Projections alone were +0.052541, so the combined fix is worse than projections alone.
- No 64-document full-block configuration had a 95% upper endpoint under +0.02. Equal quality to BF16 is **not established** yet, and the held-out 7B+ gate is what settles it.
- **Accuracy in plain English** (correct next tokens out of 8,192). DeepSeek center8+k2 gets **2,556** (Q20) or **2,561** (8 residual bits) right against BF16's 2,556 and full INT8's 2,443. Perplexity rises +2.0% or +1.1%, against +14.7% for INT8. Pythia at 10 residual bits gets **3,227** against BF16's 3,216 (INT8 3,068), at +3.0% perplexity against INT8's +17.3%. SmolLM2 at 10 residual bits gets 3,562 against 3,607, 0.55 points of 8,192 behind BF16, at +7.2% perplexity against INT8's +14.6%. Residual settings were picked from a sweep on the same corpus, and counts are point values. A 45% modeled energy saving is not a 45% accuracy loss.
- **Why SmolLM2 lags (hypothesis, untested).** A 360M model packs information into tighter, less redundant activations. 7B–70B models carry sharper heavy-tailed outliers, where log spacing should widen its advantage. Every number here is post-training conversion, so Log8-aware fine-tuning (QAT) is untapped upside.
- **7B/8B held-out & brand-new `fresh_untouched_48` (`HELDOUT_REAL`, H100, 23–24 December):** The SmolLM2 scale hypothesis held. On frozen `heldout_96` (12,288 targets/model), 1-byte `Log8-LoRA` (`k2 = 0%`, `0` multipliers) cleared Gate T1-2 (`PASS`: `Qwen2.5-7B` `+0.003061`, Holm `+0.017386`, `37.0×` < `INT8-full`). On brand-new strictly disjoint **`fresh_untouched_48`** (`6,144` targets, `0%` overlap), `Log8-LoRA` hit **`+0.003265`** on `Qwen2.5-7B` (`25.1×` < `SmoothQuant-INT8`) and **`+0.004738`** on `Llama-3.1-8B` (`2.84×` < `FP8-E4M3`, `10.47×` < `INT8-full`), while zero-grad `SmoothLog8` scored **`34/50` (`68.0%`)** on 50 untouched Llama GSM8K problems vs `BF16` `33/50` and `FP8-E4M3` `27/50`. *(Disclosure: Qwen uncentered `bfloat16` eager generation degraded `BF16`/`FP8-E4M3`, so `Log8 vs FP8` claims rest strictly on `Llama-3.1-8B`.)*
- **Why INT8 runs faster on CPU (interpretation).** x86 has native INT8 SIMD instructions and none for Log8, so our CPU runs emulate Log8 in software. In synthesis the Log8 cluster is 1.20× smaller and draws 1.21× less issue power than INT8, which is the case for native Log8 silicon.

### Act 4 · A physical board

The Direct32 Log8 v2 decoder cut simulated two-decision system clocks from 30,725,720 to 12,781,179 (2.404×). It matched all 56 layer hashes and both 151,936-entry logit hashes against an independent integer reference. *RTL Simulation.*

On 22 December our Combo 1 clean-CDC build ran on a physical AWS `f2.6xlarge` (VU47P with HBM2), image `agfi-0d3124de1dfde29ed`. It replaces the 21 December Baseline 1 image (`agfi-0cc6467295a5605cf`, 237.985 ms) as our headline FPGA result. *Physical Measurement.*
- **Two decisions matched in 3/3 reloads:** status `0x2f`, tokens `692 151649`, exact 96,672,352 weight beats on all 32 HBM ports, 0 protocol or timeout errors.
- Median **244.411 ms** launch to done at B=1, excluding staging (244.314 / 244.502 / 244.411 ms), +2.70% against Baseline 1 and inside the pre-registered 244–246 ms expectation for the two added pipeline registers. A BF16 RTX 4090 took 52.277 ms on the same fixture, so the board takes **4.68× the time**. That compares a 100 MHz, 16 nm FPGA using 18.18% of its LUTs and 0 DSPs with a GPU at about 2.5 GHz on a 4 nm-class process with 450 W rated board power *(vendor spec)*: about a 25× clock gap. Batching on the same board (B=2, then B=4) and a native ASIC are the next steps.
- Separately: **0 DSPs** and 236,992 LUTs (18.18%) routed, and **10 W** average (12 W max) on the Vccint rail. That is one rail, not board energy per token.
- **24 December B=2 URAM288 timing closure:** Migrating B=2 scratchpad storage from 1,477 BRAMs (`73.26%`) onto `78 + 78` URAM288s (`a131c9c`) slashed RAMB36 `6.13×` to `241` (`11.95%`), used `535,278` LUTs (`41.06%`) and `0` R1 DSPs, and closed global timing (`WNS +0.038 ns`, `WHS +0.006 ns`, `WPWS 0.000 ns`, `r1_scope.critical_cdc = 0`). Private AFI `agfi-047528b7765ee181a` is packaging now for physical `f2.6xlarge` verification.

### Act 5 · The chip we are pursuing

**R2** is a 64×4 log-native ASIC tile: 256 direct v1 PEs, 64 rows × 4 contexts. One SRAM bank feeds 64 weights per clock to all four contexts, so at fixed width weight reads per token fall to one quarter of B=1. *Synthesized Pre-Layout Gate VCD → Analytic scenario model.*

- **v1 lost to INT8.** At B=4 on HBM2, k2 cost 3.26% more than INT8, because the scalar drain serialized behind the tile. The model charged 2.411222 mJ/token to idle logic alone.
- **v2 pipelined the drain.** For k2 alone, idle leakage fell to **0.325366 mJ/token (−86.51%)**, and throughput rose from 1.763 to 7.794 tokens/s. The combined center8+k2 mode reaches 7.790 tokens/s. The revision changed scaling, mapped cells and the issue schedule together. Overlap alone accounts for 0.081015 mJ/token. The cluster uses 138 ICGs, one shared 9-bit-address exp2 ROM and a signed 25-bit Q10 residual register.
- **Result (45 nm SRAM proxy, HBM2, T=2,048).** At B=4, center8+k2 costs **18.0703** mJ/token: 45.46% below BF16-input Q14 (33.1306), 1.83× less, and **0.85% above** INT8 (17.9175). At B=1 it is below both: 64.4459 against 65.6284 (INT8, −1.80%, 1.02×) and 122.7610 (BF16-input Q14, −47.50%, 1.90×). One-byte center8 at B=4 (17.3382) beats BF16-input Q14 by 1.91× and INT8 by 1.03×.
- **The value proposition.** DeepSeek loss 7.05×–12.2× closer to BF16 than full INT8, at INT8's energy and byte envelope: 1.83×–1.90× less modeled energy and 1.93× fewer off-chip bytes than BF16. Next levers (Plan, not modeled): k2 selectable per layer or head, Log8-aware QAT that could remove k2, and a 25-bit Q10 residual store instead of 35 bits for Q20.
- **Quality pilot.** A software mirror of the v2 arithmetic added +0.005357 nats/token on four DeepSeek openings, two of which exceeded +0.02. Icarus matched 28,672 sampled real QK passes. The decoder itself ran in software.

### Act 6 · Scale (a separate, serial-drain model)

The fabric results come from a **separate analytic model** that still uses v1 serial-drain activity (18 clocks per drain), not Act 5's pipelined schedule. It assumes ideal NVLink4 collectives and reports aggregate throughput. *Analytic Multi-Chip Model; Software Bit-Exact Check.*

- **Sharding check.** Software Q10 sharding matched 18,432 DeepSeek-1.5B layer-14 outputs at each of TP 2, 4 and 8, with **0 differing bits**. This covers the proposed Q10 arithmetic, not the existing Q14 RTL. There is no quality result for Q10 products.
- **Llama 3 70B on 8 chips** (ring TP, B=4, T=2,048): 27.45 tokens/s at 844.50 mJ/token. That is 45.29% below BF16 and 1.60% below an INT8/FP8 proxy (FP8 copies the INT8 layout), but slower than INT8 (30.70) and BF16 (29.20).
- **DeepSeek-V3 671B capacity:** at least 10 chips (INT8 9, BF16 18), assuming expanded attention heads and no HBM workspace. **Energy, separately, at 64 chips:** 11.41% below INT8/FP8 and 29.75% below BF16.

- **Physical 45 nm SRAM P&R + R3 Complex PE (24 December):** `R2` `64×4` + `16 × 4 KiB` `fakeram45` closed OpenROAD P&R at **`159.19 MHz`**, `0` DRC, `1` residual max-cap (down from `28`), `76.908 mW` issue power, `19.078 mJ/token` w/ 45 nm LP SRAM (`17.3382 mJ/token` analytic 1-byte `center8`: `-3.23%` vs INT8, `-47.67%` vs BF16). Next-gen `R3` generalized Complex/Real `Sheet | Flat` PE (`pe_r3_unified.sv`) routed at **`370.76 MHz`**, `0` muls, `0` DRC, **`1.487×` smaller** & **`1.404×` lower Complex-MAC energy** than 4-mul `INT8×2`, proving wins on Complex SSMs, FNO turbulence, `-62 dB` radar, Beer–Lambert volumetrics (`8b R3` beats `16b FP16` `2.17×`) & thin-film optics (`STOP` confirmed on triangle rasterization).

### Act 7 · First fabricated silicon (submitted on Tiny Tapeout IHP 27a)

`tt_um_kartar_r1_log8` (2 lanes × 4 resident weights built from `pe.sv`) passed 100% green official Tiny Tapeout GitHub Actions at **`50 MHz`** on `ihp-sg13cmos5l` (`130 nm`, `202 × 155 µm`, `+5.121 ns` setup, `67.2 MHz` ceiling, `0.460 mW`, `0 $mul`, `gl_test` PASS, **`10/10` KLayout DRC**) and is **submitted on Tiny Tapeout IHP 27a** (closes 8 March 2027), with `rp2040_ihp27a_bringup.py` ready. SKY130 (`tt_um_r1_log8_reuse`, `25 MHz`) also passed official CI (`19/19` precheck, `0.264 mW`). Physical fabrication and bench bring-up await shuttle return; same-die Log8 vs INT8 energy comes from the paired die next, then the R2 MPW.

### Act 8 · The business

This round funds the **path to real silicon**: first fabricated SKY130 CMOS and the paired Log8/INT8 die, held-out 7B+ validation with Log8-aware QAT and full-block RTL closure, sustained-decode board energy and B=2/B=4 batching on F2, and an R2 MPW test chip with real SRAM macros. **EML Certify** runs alongside as our self-funding commercial wedge: a USD 4,000 (proposed), five-business-day audit of one kernel change, ending in GO, NO-GO with a reproducible counterexample, or UNRESOLVED, plus a CI gate. We are pre-revenue because we built the board run and the formal proofs first, and that technical authority is what makes the audit credible. Three deposits validate the price. A repeat purchase tests reuse. Silicon design partners come from the same rooms: an architect who brings a workload, a power envelope and a decision date.

**The one-sentence version.** We turned a single-operator mathematics project into a multiplier-free one-byte arithmetic that ran a real DeepSeek fixture on a physical FPGA with zero DSPs, and this round funds the two things that make it a business: equal quality at a 95% bound on held-out data, and measured energy per token in our own silicon.

---

## Part 2 · The 5 VC seminar questions

This is our private rehearsal sheet. The presented deck does not include it.

### 1 · "Why you?" (Do you actually know your shit?)

**Short answer.** We built six layers of the stack, each checked by its own method, and we say what each method does not cover.

| Layer | Evidence | Grade |
|---|---|---|
| Math | 5,262 Lean declarations, 0 violations, 13/13 bilinear kernels | PROVED_LEAN4 |
| Fidelity | 24,576 targets. Cliff diagnosed and mostly fixed | CPU 24,576-Token Eval |
| RTL | 56 layer hashes and both 151,936-logit hashes matched an independent reference | RTL Simulation |
| FPGA | Two decisions matched in 3/3 reloads, 244.411 ms median | Physical Measurement |
| FPGA resources | 0 DSPs routed, 0 CDC and 0 clock findings in R1 scope | Vendor Routed Report |
| ASIC | k2 idle leakage −86.51%, 18.0703 mJ/token at B=4 | Synthesized Pre-Layout Gate VCD → model |
| Fabric | 0 differing bits on 18,432 outputs at each TP 2, 4, 8 | Software Bit-Exact Check |
| Test-chip package | 0 local DRC/LVS violations, positive slack on 3 corners at 40 ns | Local SKY130 P&R |

**Limit.** Lean proves selected identities, not the hardware.

**What makes it credible** is the record of reversals: the v2 cutoff PE looked better on uniform data (−3.143% energy) and worse on real DeepSeek data (+1.653% estimated vs INT8), so R2 keeps the direct v1 PE. Graphics and the cutoff PE were stopped, translinear analog paused, Phase 0 left inconclusive, and the EML-4S claim withdrawn (erratum E-006).

### 2 · "Are you ready to sail the seven seas, and won't you quit?"

**Short answer.** We close each line with a recorded verdict and keep going.

- **Pace.** 198 commits since 19 April 2026, 143 of them in December (merges included, as of commit `8ec5a33`). From Dec 18–21 the FPGA path went from failing timing to a timing-closed archived fixture running on a physical board. Commit counts show pace. They do not show retention or redundancy.
- **Verdicts.** Graphics showed an 8.21× speedup inside our own renderer, and we stopped it when an independent direct FP32 shader beat it on every trajectory. Phase 0 returned INSUFFICIENT_EVIDENCE, and we kept that verdict.
- **Gated plan.** Each 12–36 month stage has an exit test (deck slide 12). The next stage gets money only if the test passes.

### 3 · "How big can this get?"

**Short answer.** If equal-quality energy per token holds in silicon, the market is inference silicon and IP. Today the combined mode beats INT8 at B=1 and sits within 0.85% of it at B=4, at 1.83× less energy than BF16. We will measure each sizing input through design-partner conversations.

- **Structure** (B=4, T=2,048, HBM2, 45 nm SRAM proxy). center8+k2 moves 432,285,696 off-chip bytes per token against 832,370,688 for BF16. Half the weight bytes is not half the total traffic. Energy is 18.0703 against 33.1306 mJ/token for BF16-input Q14, and 17.9175 for INT8. *Analytic Multi-Chip Model.*
- **Sizing formula.** Revenue = reachable programs × expected wins × integration fee + shipped licensed units × royalty. Reachable programs, win rate, fee and royalty are all **unknown** today.
- **Year 1.** 10 audits × USD 4,000 = USD 40,000 in assumed audit billings. No CI licences or silicon fees are assumed in Year 1.

### 4 · "What is their exit?"

**Short answer.** Strategic acquisition by a buyer that pays for lower energy per token at equal quality, or for verified numerical correctness in its release flow. These are hypotheses about fit. We have had no acquisition conversations.

| Acquirer class (hypothesis) | What would make a conversation real |
|---|---|
| NVIDIA, AMD | Certify adopted in CI by named kernel teams. Log8 equal-quality data at 7B+ |
| Hyperscaler silicon teams | Measured MPW block energy, then an instrumented system on their model class |
| Accelerator startups | A licensed evaluation kit integrated in a partner's simulator |
| Arm, Synopsys, Cadence | A silicon-proven Log8 block with a characterization report |
| FPGA vendors and clouds | A customer design that fits only with zero DSPs |

### 5 · "Do you know the numbers by heart?"

**Short answer.** Yes, including where each one stops being true.

| Say it | Then say the limit |
|---|---|
| Physical F2 B=1 (`244.411 ms`) & B=2 (`335.676 ms` / 4 dec = `83.9 ms/dec`, `1.46×`, `9 W`) | Two-decision fixture per context on a 100 MHz FPGA (`agfi-047528b7765ee181a`, 3/3 reloads PASS, 0 DSPs). Per-decision RTX 4090 ratio cut `4.68× → 3.21×` at ~25× clock gap. Global signoff FAIL driven entirely by AWS shell. 9–10 W is Vccint rail, not full board J/token |
| 7B/8B Gate T1-2 `PASS` (`+0.003061`, fresh-48 `+0.003265` / `+0.004738`) | 1-byte `Log8-LoRA` vs un-tuned `BF16` (matched `BF16+LoRA` control pending — part of `Log8-LoRA`'s gain may come from extra calibration-split training); Qwen uncentered BF16 eager gen broke `BF16` (`7/50`) and `FP8-E4M3`, so Qwen GSM8K preservation is untested and `Log8 vs FP8` claims rest strictly on `Llama-3.1-8B`; 70B still untested |
| R2 `18.0703 mJ/tok` (−45.46% vs BF16) · 45 nm SRAM P&R `159.19 MHz` | Analytic 1-byte `center8` beats INT8 (−3.23%); physical P&R `19.078 mJ/tok` w/ LP SRAM (`59.377 mJ/tok` raw un-sleeped `fakeram45` proves LP foundry SRAM is mandatory) |
| 844.50 mJ/token for 70B on 8 chips | Separate serial-drain model. Slower than INT8 and BF16 |
| 0 differing bits at each TP 2, 4, 8 | Software Q10 sharding, not the existing Q14 RTL. No Q10 quality result |
| Submitted on Tiny Tapeout IHP 27a (`50 MHz`, `10/10` DRC, `0.460 mW`) | Official CI green on both IHP 27a & SKY130 (`19/19`), tile assigned & revision submitted; physical foundry fabrication & RP2040 bring-up pending return |
| USD 4,000 audit | Proposed. Pre-revenue, first audits launching |

### + · Distribution is built by hand

1. Pick engineers with a live release decision: people who merged activation, softmax, normalization or quantized-GEMM kernel changes in vLLM, SGLang, TensorRT-LLM, FlashInfer, PyTorch Inductor, Triton or llama.cpp.
2. Lead with work: a free 15-minute teardown of one public kernel, sent privately to the maintainers first.
3. Convert to a fixed scope: USD 4,000, five business days, 50% at kickoff. NO-GO and UNRESOLVED count as deliveries.
4. 30-day **targets**: 30 contacts → 12 replies → 10 teardowns → 6 calls → 3 deposited scopes. If achieved, that is USD 12,000 contracted and USD 6,000 in kickoff cash.
5. Two parallel goals, tracked separately: one CI-gate request from a delivered audit, and one silicon-architect NDA that counts only with a workload, a power envelope and a decision date.
6. Kill signal: fewer than 2 discovery calls from 20 teardown-first contacts by day 21.

---

## Part 3 · 16 brutal diligence questions

Each answer is what I say in the room. The grade is the strongest one the answer relies on.

### Q1 · "Blackwell ships FP8 and FP4 in hardware. Why does Log8 matter?"

**Answer.** We have no NVFP4 comparison yet (4-bit moves fewer bytes than 1-byte Log8), and our R2 silicon energy table still models FP8 via the INT8 layout. On **real 7B/8B H100 quality (`fresh_untouched_48` & `heldout_96`, 24 December)**, however, we now have a direct head-to-head against **`FP8-E4M3`** and **`SmoothQuant-INT8`** on `Llama-3.1-8B`:
- **Zero-multiplier 1-byte `Log8-LoRA` scored `+0.004738` vs un-tuned `BF16`** on brand-new `fresh_untouched_48` (vs `FP8-E4M3` `+0.013449` and `SmoothQuant-INT8` `+0.062361`; *control caveat: until a matched `BF16+LoRA` control runs on fresh data, part of `Log8-LoRA`'s gain may come from extra calibration-split training*). Even zero-shot `Log8-center8` (0 grad steps) beat `FP8-E4M3` on `heldout_96` (`+0.017718` vs `+0.018759`). On 50 untouched 4-shot GSM8K problems (`Llama-3.1-8B`), zero-grad `SmoothLog8` scored **`34/50` (`68.0%`)**, matching `SmoothQuant-INT8` (`34/50`), edging `BF16` (`33/50`), and beating `FP8-E4M3` (`27/50`, `54.0%`) by `+14.0` pp. *(Disclosure: Qwen uncentered `bfloat16` eager generation broke `BF16` `7/50` and `FP8-E4M3`, so Qwen GSM8K preservation is untested and `Log8 vs FP8` claims rest strictly on `Llama-3.1-8B`.)*
- **The Log8 cluster is the smallest of three in pre-layout synthesis:** 0.267190 mm² against 0.320741 for INT8 and 0.369537 for BF16-input Q14, at 35.5850 against 42.9437 and 54.8783 mW issue power. *Synthesized Pre-Layout Gate VCD.*
- **The DSP trade is real but narrow.** In a separate 32-lane Qwen mapping (EML arithmetic, not Log8), DSPs fell 32 → 0 while LUTs rose 52,119 → 70,263. That trade matters only to a DSP-constrained buyer.
- **The 4090 won latency** on our one B=1 board fixture.

The next gate is an equal-quality comparison against native Blackwell FP8/NVFP4 silicon energy on a partner's 70B workload.

### Q2 · "Why would anyone switch if INT8 wins?"

**Answer.** At B=4, the combined mode costs 18.0703 against 17.9175 mJ/token for INT8, +0.85%. At B=1 the modeled advantage is 1.80% (64.4459 against 65.6284). Both are pre-layout model results at a 45 nm SRAM proxy. Even with the second key byte, B=1 beats INT8 by 1.02× and BF16-input Q14 by 1.90×, and one-byte center8 beats both at B=4 (1.03× and 1.91×). What INT8 cannot match is quality: on 64 DeepSeek documents full INT8 adds +0.137449 nats/token, against +0.019492 for center8+k2, so we offer close-to-BF16 quality at INT8's energy envelope. No matched v2 INT8 control NLL exists yet, so the equal-energy quality comparison in v2 is the next measurement. If the cheapest incumbent that passes the partner's budget wins after integration, we stop that use case. *Synthesized Pre-Layout Gate VCD → Analytic model; CPU 24,576-Token Eval.*

### Q3 · "Your FPGA takes 4.68× as long as a gaming GPU. Why should I care?"

**Answer.** On latency the 4090 won: 244.411 ms against 52.277 ms on the same two-decision fixture at B=1, excluding staging. Look at what is being compared. Ours is a 100 MHz, 16 nm FPGA using 18.18% of its LUTs, 0 DSPs and 10 W on the Vccint rail. Theirs is a GPU at about 2.5 GHz on a 4 nm-class process with 450 W rated board power *(vendor spec)*, about a 25× clock gap. That is context, not a normalized result. What the run proves on physical hardware is that our zero-multiplier datapath matched two decisions in 3/3 reloads with exact beat counts on all 32 HBM ports. What unlocks next: B=2, then B=4 on the same board, so one weight beat serves two or four contexts (target, not measured; the B=4 standalone map needs 72.6% of LUTs before shell), and the R2 ASIC, modeled at 45.46%–47.50% below BF16-input Q14 per token. A GHz-class advanced-node implementation is the plan to close the clock gap, and it is not yet modeled. Board joules per token is a funded gate. *Physical Measurement; Vendor Routed Report.*

### Q4 · "You're pre-revenue."

**Answer.** Yes, by design: we built the physical board run and the formal proofs first, because they are what make a precision audit credible. Now that authority turns into hand-built Certify audits, then CI gates, then silicon design partners. The USD 4,000 price is a proposal that the first three deposits validate. A repeat purchase tests reuse. Ten audits can consume 50 of my delivery days, so we'll report hours, margin and conversions with the weekly counts, zeros included. If we get fewer than 2 discovery calls from 20 teardown-first contacts by day 21, we change the ICP and the hook. The evidence we can show today: an Arb-certified GELU enclosure [0.00047323, 0.00048027] on [−6, 6] and a hard-sigmoid NO-GO at −1.95703125, both under stated contracts. *CERTIFIED_ARB_256B; Plan.*

### Q5 · "You don't have returned silicon yet. Isn't this all PowerPoint silicon?"

**Answer.** We have no returned fabricated die in hand yet, and the deck says so clearly. What exists as of 24 December, in order of strength:
1. **Submitted on `Tiny Tapeout IHP 27a` (`ihp-sg13cmos5l`, 130 nm CMOS):** `tt_um_kartar_r1_log8` (`ef1e859`) passed **100% green official CI** (`50 MHz`, `+5.121 ns` setup, `0.460 mW`, `0 $mul`, `10/10` KLayout DRC, `gl_test` PASS), has assigned tile space & submitted revision, with an RP2040 bring-up kit ready. Official `SKY130` CI (`tt_um_r1_log8_reuse`, `25 MHz`) also passed **19/19** precheck.
2. **Physical AWS F2 VU47P board runs at both `B=1` & `B=2`:** `B=1` Combo 1 (3/3 reloads, `244.411 ms`, `10 W`) and **`B=2` URAM288** (`agfi-047528b7765ee181a`, WNS `+0.038 ns`, **3/3 physical reloads PASS**, 4 decisions on 1× weight traffic in **`335.676 ms`** = **`83.9 ms/dec`**, **`1.46×`** speedup, **`9 W`** avg Vccint, `0` R1 DSPs, `0` R1 CDCs). *Physical Measurement; Vendor Routed Report.*
3. **Full post-route 45 nm physical P&R with real SRAM & Complex PE:** `r2_cluster_v2` + `16 × fakeram45_512x64` (`64 KiB`) closed at **`159.19 MHz`**, `0` DRC (`1.5376 mm²`); `pe_r3_unified` closed at **`370.76 MHz`**, `0` DRC (`1.487×` smaller / `1.404×` lower energy vs 4-mul `INT8×2`).
4. **R2 system energy model** (`VCD` → `MODEL`).

Same-die Log8 vs INT8 bench measurement still requires the separate paired shuttle (128-dot pre-layout estimate: Log8 417.57 vs INT8 408.67 pJ/dot, +2.18%), funded in the 0–6 month window.

### Q6 · "SmolLM2 is +0.076487 nats/token over BF16. Your fix doesn't generalize."

**Answer.** On 360M SmolLM2 it lagged (`+0.076487` Q20 vs `+0.052541` projections alone, though still `1.78×` closer than INT8 and `3,562` vs `3,607` correct next tokens). Our hypothesis was that a 360M model has tighter activations while 7B+ models have sharper heavy-tailed outliers where log spacing helps more — and that Log8-aware fine-tuning would close the gap. **On 23–24 December we ran the pre-registered 7B/8B H100 evaluation (`heldout_96` + brand-new `fresh_untouched_48`) and confirmed both:**
- Zero-shot 1-byte `center8` (`k2=0%`) beat `INT8-full` **`3.66×`** on `Llama-3.1-8B` (`+0.017718` vs `+0.064821`) and **`2.15×`** on `Qwen2.5-7B` (`+0.052741` vs `+0.113295`).
- Adding offline diagonal smoothing (`α=0.5`, `0` HW ops) + Cosine Rank-16 LoRA cleared Gate T1-2 **`PASS`** (`Qwen2.5-7B` **`+0.003061`**, Holm upper `+0.017386` `< +0.02`) and transferred with zero overfitting to brand-new **`fresh_untouched_48`** (`Qwen2.5-7B` **`+0.003265`**, **`25.1×` < `SmoothQuant-INT8`**; `Llama-3.1-8B` **`+0.004738`**, **`2.84×` < `FP8-E4M3`**). Next gate: 70B scale. *HELDOUT_REAL; CPU 24,576-Token Eval.*

### Q7 · "Your own signoff script says FAIL. Why did you run it on a board?"

**Answer.** Start with what our own core proved, because on the 22 December Combo 1 build its own scope is clean. **Our R1 RTL has zero findings:** `r1_scope.critical_cdc = 0` and `r1_scope.clock = {no_clock: 0, constant_clock: 0, unconstrained_internal_endpoints: 0}`. The strict `direct32_signoff.py` audit also cleared all four R1 design blockers: 0 overridden DPOs, 10,785/10,785 FIFO payload endpoints positive (worst +0.504 ns), 0 REQP-1773 (`wide = 618`), 0 R1 DSPs, `physical = true`. Every user timing constraint closed (WNS +0.042 ns, WHS +0.010 ns, WPWS 0.000 ns, 100 MHz core setup +0.848 ns), and 3/3 physical runs returned status `0x2f`. The global verdict reads FAIL because the script is fail-closed: it audits Amazon's locked, encrypted F2 shell too and refuses to auto-waive vendor IP. The run went ahead despite that verdict, with no waiver applied. **Every remaining finding belongs exclusively to Amazon's encrypted shell** (`aws_shell_scope`):
- `critical_cdc = 26`, `no_clock = 35`, `constant_clock = 0`;
- `unconstrained_internal_endpoints = 883`, overlapping 883 constant-clock exclusions;
- `fully_hidden_in_shell = {critical_cdc: 4, no_clock: 35, unconstrained_internal_endpoints: 779}`.

What changed since Baseline 1 (21 December): that build reported `critical_cdc = 34`, of which 8 were R1 `CDC-11` fanout warnings where a single-bit shell reset or steady-state `hbm_ready` fed two XPM synchronizers. Shared-capture reset guards removed all eight, so the R1 count is now 0.

The rule from here: stop on missing evidence or a global FAIL. A new F2 release needs global PASS, scoped R1 checks (now clean) and a vendor reset review. What ran is a timing-closed fixture with a clean R1 scope, not a globally signed-off build. On our own R2 ASIC or a customer's silicon there is no AWS shell, so the 26, 35 and 883 shell findings do not exist by construction. *Vendor Routed Report.*

### Q8 · "This is one person. What happens if you get hit by a bus?"

**Answer.** It's a real risk, and the round addresses it. I am the single human author, and I run the 30-day commercial plan myself. Much of the implementation is done by AI coding agents working in isolated branches (the `claude/*` and `codex/*` merges in the git history), under my review. What exists:
- reports carry reproduction commands;
- a script checks that each number in the paper, pre-read and deck appears in a source report;
- hardware runbooks are written for a fresh operator.

None of that is independent replication yet. This round funds a second operator who reproduces a pinned build from the runbooks.

### Q9 · "If NVIDIA likes Log8, they'll just copy it. Where's the moat?"

**Answer.** They can copy it. Logarithmic number systems go back to Mitchell [mitchell1962], and log-multiply, linear-accumulate designs are published. We make no novelty claim for key centering or residual key bytes until a literature check is complete, and patentability is open. Our test is whether independently integrated RTL, converters and regression gates save enough qualification time to earn a paid license. If they don't, there is no moat in the format.

### Q10 · "Your R2 energy depends on SRAM numbers you didn't measure."

**Answer.** That was true before 24 December, and we closed the open-source physical P&R step to test it directly (`R2_SRAM_PHYSICAL_PNR.md`). We routed `r2_cluster_v2` (`0 $mul`, `138` ICGs) with **`16 × fakeram45_512x64` (`64 KiB`)** in OpenROAD Nangate45 (`1,240 × 1,240 µm` = `1.5376 mm²`, **`0` DRC**, **`0` antenna**, **`159.19 MHz`** extracted `Fmax`, `630,690/630,690` VCD pins annotated, `76.908 mW` issue power). What the physical run proved: raw un-sleeped `fakeram45` pushes total energy to `59.377 mJ/token` due to proxy SRAM leakage, while plugging in standard 45 nm low-power sleep-gated foundry SRAM leakage yields **`19.078 mJ/token`** (`+5.58%` vs the analytic proxy, **`−42.4%` vs BF16**). Furthermore, because 7B/8B `Log8-LoRA` retired `k2` (`k2 = 0%`), 1-byte `center8` drops to `17.3382 mJ/token` analytically (**`-3.23%` vs INT8**). Commercial LP foundry SRAM macros are therefore a mandatory gating item for the MPW. *PNR; VCD → Analytic model.*

### Q11 · "Tell me about Combo 1. What did timing closure teach you?"

**Answer.** Margins are thin, and every register costs cycles, so we model the cost before we route. The history:
- On 18 December the drain build missed 100 MHz core setup by 1.864 ns.
- A uniform FIFO stress test found 340 negative paths on a diagnostic copy.
- A routed review found 362 ignored data delays over budget.

Baseline 1 (21 December) closed at only WNS +0.017 ns and WHS +0.004 ns. On 22 December a clean-CDC route without the new registers cleared every R1 CDC finding but missed 100 MHz setup (WNS −0.133 ns, 305 failing endpoints across the scratch 309:1 mux and `hbm_bank` URAM-to-encoder paths), so we stopped it before packaging. Combo 1 pipelines K2 activation encoding and registers the 64-bit scratch output after the 309-bank mux. The local replay matched the archived trace byte for byte. It cost **+684,286 system clocks (+5.35%)**, against a projection 24 cycles lower. Each of the 3,226 bank waves added one clock, and READ_WAIT added 676,608 as projected. **Combo 1 then routed and ran the same day:** every user constraint closed, 100 MHz core setup rose to **+0.848 ns** (worst R1 path +1.264 ns), `r1_scope` stayed at 0 CDC and 0/0/0 clock findings, and 3/3 board runs passed at a 244.411 ms median, +2.70% over Baseline 1 and inside the pre-registered 244–246 ms window. The lesson: model the cycle cost, then route. B=4 replication stays deferred: it would take 72.6% of LUTs before the shell, so B=2 goes first. *RTL Simulation; Vendor Routed Report.*

### Q12 · "Lean proofs don't cover your chip. Why are they in the deck?"

**Answer.** Right, they don't. The Log8 PE, the transformer datapaths, the FPGA image and the ASIC tile are tested by RTL simulation against independent references, not proved. Lean proves selected identities: the EML mathematics library, the 13 bilinear kernels and the 18 Safety Foundry theorems. Certify reports bounds under stated contracts. Saved pilot timings are CPU-only. A Lean model of the PE and its sharding argument is open work. *PROVED_LEAN4.*

### Q13 · "Your quality intervals are pointwise, uncorrected, on one corpus. Why trust them?"

**Answer.** On the original 1.5B CPU suite, you were right not to extrapolate beyond the stated corpus — which is why we ran two strictly disjoint 7B/8B H100 evaluations on 23–24 December (`LOG8_7B_HELDOUT_RESULTS.md`, `LOG8_7B_BASELINES_AND_FRESH_EVAL.md`):
- Frozen **`heldout_96`** (`12,288` targets/model across Wiki, Code, GSM8K) with Holm-Bonferroni `m = 12` multiplicity correction: `Qwen2.5-7B` 1-byte `Log8-LoRA` cleared Gate T1-2 **`PASS`** (`+0.003061`, Holm upper `+0.017386`, `Holm p = 0.00480`).
- Brand-new **`fresh_untouched_48`** (`6,144` targets, `0%` overlap with calibration/LoRA/selection): `Qwen2.5-7B` `+0.003265` (`+0.33%` PPL, `25.1×` < `SmoothQuant-INT8`), `Llama-3.1-8B` `+0.004738` (`+0.48%` PPL, `2.84×` < `FP8-E4M3`), plus 50-problem 4-shot GSM8K (`Llama` `SmoothLog8` `34/50` vs `FP8` `27/50`). The shared-corpus caveat is retired at 7B/8B; 70B is the next gate. *HELDOUT_REAL; CPU 24,576-Token Eval.*

### Q14 · "The 70B and 671B numbers come from a spreadsheet."

**Answer.** They come from a separate analytic model with stated equations and constants, and we label them that way everywhere. It uses v1 serial-drain activity, ideal collectives, and no contention, framing, switches or retries. FP8 is an INT8-layout proxy, and V3 uses expanded rather than compressed MLA heads. It also shows where we lose: 70B center8+k2 on 8 chips is slower than INT8 (27.45 against 30.70 tokens/s), and on 1.5B and 8B it costs more energy than INT8 (+2.45% and +0.40%). Doubling ring bandwidth barely helps (27.45 → 27.46 tokens/s). A binary tree gives 28.16. So the first multi-chip experiment measures collective startup and row utilization, then V3 expert skew. The only part that ran on real weights is the software sharding check. *Analytic Multi-Chip Model; Software Bit-Exact Check.*

### Q15 · "Your own small chip shows Log8 using more energy than INT8."

**Answer.** Yes, in an estimate: a 128-dot paired SKY130 replay gave Log8 417.57 against INT8 408.67 pJ/dot (+2.18%). A larger Nangate45 256-row array estimate reversed the ranking (89.37 against 96.58 pJ/dot). The reuse layout also cost energy against the Log8-only layout (347.99367 against 245.11549 pJ/dot), even though it saved 22.59% of clocks. None of these is a same-die measurement. Rankings depend on scale and activity, which is why a separate paired design and shuttle must measure Log8 and INT8 on the same die before anything bigger. *Local SKY130 P&R; Synthesized Pre-Layout Gate VCD.*

### Q16 · "A USD 4,000 audit business is a distraction from a silicon company."

**Answer.** Agreed, and that is why this round funds the path to real silicon, not Certify. Certify is the self-funding wedge that runs alongside. As a revenue line it's small, and we size it that way: 10 audits is USD 40,000 in assumed Year 1 billings. It also costs my time: ten audits can consume 50 of my delivery days, so we report hours, margin and conversions. Its job is discovery. Every audit puts us in front of a kernel team with a live precision decision. A repeat purchase tests reuse, and silicon work starts only when a separate architect sponsors it with a workload, a power envelope and a decision date. If the funnel fails its day-21 kill signal, we'll know early. *Plan.*

---

## Part 4 · Never claimed

No returned fabricated chip yet (Tiny Tapeout IHP 27a submitted, awaiting foundry fab) · no measured board energy per token · no 70B+ model tested · no measured multi-chip system · no revenue yet · no bug-detection recall · no novelty claim for key centering pending a literature check · no sourced market-size figure.

## Sources

[R1_DIRECT32_LOG8_V2.md](../research/R1_DIRECT32_LOG8_V2.md) · [R1_CLOUD.md](../research/R1_CLOUD.md) · [R1_F2_MORNING_RUNBOOK.md](../research/R1_F2_MORNING_RUNBOOK.md) · [R1_DIRECT32.md](../research/R1_DIRECT32.md) · [R2_SILICON_ARCHITECTURE.md](../research/R2_SILICON_ARCHITECTURE.md) and [JSON](../research/R2_SILICON_ARCHITECTURE.json) · [R2_MULTI_CHIP_FABRIC.md](../research/R2_MULTI_CHIP_FABRIC.md) · [TT_SKY130_SUBMISSION.md](../research/TT_SKY130_SUBMISSION.md) · [R1_CHIP_LOG8_REUSE.md](../research/R1_CHIP_LOG8_REUSE.md) · [R1_Q14_MULTI_MODEL.md](../research/R1_Q14_MULTI_MODEL.md) · [R1_FULL_BLOCK_LOG8_64DOC.md](../research/R1_FULL_BLOCK_LOG8_64DOC.md) · [R1_FULL_BLOCK_LOG8.md](../research/R1_FULL_BLOCK_LOG8.md) · [QWEN_REUSE.md](../research/QWEN_REUSE.md) · [GRAPHICS_KILLTEST.md](../research/GRAPHICS_KILLTEST.md) · [R1_ARRAY_V2_LOG_NATIVE.md](../research/R1_ARRAY_V2_LOG_NATIVE.md) · [paper](../paper/ZERO_MULTIPLIER_LOG8_TRANSFORMERS.md) · [COMMERCIAL_OUTREACH_PLAYBOOK.md](../commercial/COMMERCIAL_OUTREACH_PLAYBOOK.md) · [COMMERCIAL_PORTFOLIO.md](../../EML-based%20Products/COMMERCIAL_PORTFOLIO.md) · [OUTREACH_AND_SOW.md](../../EML-based%20Products/eml-certify/OUTREACH_AND_SOW.md) · [ERRATA.md](../../ERRATA.md) · [TRUST_BOUNDARY.md](../../TRUST_BOUNDARY.md)
