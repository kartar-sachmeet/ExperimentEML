# ExperimentEML — Verified EML-Based Tooling, Lean 4 Proofs, Zero-Multiplier Silicon & 100M EML-LM Scaling

**EML Atlas** · Run `python -m eml.atlas_server --port 8090` and open [the research map](http://127.0.0.1:8090/) or [the mathematical workbench](http://127.0.0.1:8090/workbench). To refresh the website copy, run `node scripts/sync-eml.mjs PATH_TO_EXPERIMENT_EML` in the Kartar website checkout.

**New to the repo?** [Start here](START_HERE.md) for the architecture, current experiments and required checks.

[Mining to formula search](docs/research/MINING_FEEDBACK.md) · Reuse shared expressions in the decoder and trace their source families.

[Hardware feedback](docs/research/HARDWARE_FEEDBACK.md) · Pass a representative probe batch to compare both DAGs on CPU or Vulkan before mining.

[Lean-checked compiler rewrites](docs/research/VERIFIED_REWRITES.md) · Enable `verified_rewrites=True` to optimize shared outputs before scheduling and mining.

[Find existing tools](docs/TOOL_INVENTORY.md) · [Searchable source index](docs/TOOL_INDEX.tsv)

[Feedback-loop audit](docs/FEEDBACK_AUDIT.md) · Trace outputs and their consumers with `python3 scripts/tool_index.py --feedback`.

Search the live checkout with `python3 scripts/tool_index.py wavefront`. See [reviewed implementations, checks and evidence](docs/TOOL_ROUTES.tsv) and [search instructions](docs/TOOL_INVENTORY.md).

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24827580.svg)](https://doi.org/10.5281/zenodo.24827580)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Lean 4](https://img.shields.io/badge/Lean%204-5%2C262%20decls%20%7C%20167%20modules%20%7C%200%20sorry-brightgreen)](lean/EML.lean)
[![Zero-Multiplier RTL](https://img.shields.io/badge/Track%20B%20RTL-DSP48E2%3D0%20%7C%20116%2F116%20tests-brightgreen)](experiments/EML_LM_TRACK_B_SILICON_AND_SCALING_LAW_PROOF.md)
[![Trust Boundary](https://img.shields.io/badge/Epistemic%20Policy-TRUST__BOUNDARY.md-informational)](TRUST_BOUNDARY.md)
[![Errata](https://img.shields.io/badge/Honest%20Corrections-ERRATA.md-orange)](ERRATA.md)

**Evidence first, claims second.** `ExperimentEML` (Kartar AI Labs) is a verified mathematical tooling, formal-proof, zero-multiplier FPGA/ASIC hardware, and `EML-LM` scaling-law suite built around Odrzywołek's single operator `eml(a, b) = exp(a) - Log(b)`, which with the constant `1` generates the elementary functions in the paper's sense (multivalued-log monodromy arguments show that not every algebraic function is an EML term; see [Related work](#related-work)).

**Commercial evaluation?** Start with [EML-based Products/START_HERE.md](EML-based%20Products/START_HERE.md), the [commercial portfolio review](EML-based%20Products/COMMERCIAL_PORTFOLIO.md), and the [CPU activation release pilot](EML-based%20Products/eml-certify/PILOT.md).

---

## Try the native EML assistant

Run `.venv/bin/python -m experiments.eml_lm_scaling.eml_chat hi` with the local 100M checkpoint. Omit `hi` for an interactive prompt. [See both models’ actual replies and the software and hardware results](docs/research/EML_CHAT.md).

## 24 December 2026 — Silicon Tapeout, 7B/8B Baselines & Fresh Eval, AWS F2 B=2 Timing Closure, R2 SRAM P&R & R3 Complex Silicon

- **[Tiny Tapeout `IHP 27a` Tapeout Submitted & `SKY130` Official CI Green](docs/research/TT_IHP27A_SUBMISSION.md)** · Our multiplier-free `2×4` Log8 weight-reuse core (`0 $mul`) passed **100% of official Tiny Tapeout GitHub Actions** (`gds`, post-layout `gl_test`, official `precheck`, `docs`, `test`, `viewer`) on **both** shuttles and has **assigned tile space + submitted revision on `Tiny Tapeout IHP 27a`** (`ihp-sg13cmos5l`, 130 nm CMOS, [kartar-sachmeet/tt-r1-log8-ihp27a](https://github.com/kartar-sachmeet/tt-r1-log8-ihp27a), commit `ef1e859`, `tt_um_kartar_r1_log8`): **`50 MHz` (`20 ns`)** closed across all PVT corners with **`+5.121 ns`** worst-case setup slack (`67.2 MHz` ceiling), **`+0.142 ns`** hold slack, `0` slew/cap/lint/latch violations, `3,169` cells (`77.83%` util in `202 × 155 µm`), **`0.460 mW`** (`~217 GOPS/W` in 130 nm), **`10/10` KLayout precheck**, and interactive 3D GDS at [kartar-sachmeet.github.io/tt-r1-log8-ihp27a](https://kartar-sachmeet.github.io/tt-r1-log8-ihp27a/). Official `SKY130` (`ttsky27a`, [kartar-sachmeet/tt-r1-log8](https://github.com/kartar-sachmeet/tt-r1-log8), `5f6ad2f`) also passed **19/19 precheck** at `25 MHz` (`+6.973 ns` worst-corner slack, `0.264 mW`). RP2040 bring-up kit ([rp2040_ihp27a_bringup.py](hardware/tt_r1_log8_reuse/host/rp2040_ihp27a_bringup.py)) ready for returned silicon.
- **[Pre-Registered Held-Out 7B/8B Validation (`HELDOUT_REAL`) & Brand-New `fresh_untouched_48` Baselines](docs/research/LOG8_7B_BASELINES_AND_FRESH_EVAL.md)** ([full held-out report](docs/research/LOG8_7B_HELDOUT_RESULTS.md)) · Evaluated full-block Log8/integer execution on **96 frozen held-out documents (`12,288` targets/model)** plus a **brand-new strictly disjoint `fresh_untouched_48` corpus (`6,144` targets, `0%` overlap, SHA `506b7e1e7f03...`)** and **50 untouched 4-shot GSM8K problems** on NVIDIA H100 (8/8 CUDA bit-exact self-test against C++ Q14/Q18 reference):
  - **Gate T1-2 `PASS` (`heldout_96`, 1-byte `k2 = 0%`, `0` multipliers):** Offline diagonal channel smoothing (`α = 0.5`, `0` grad steps, `0` HW ops) + Cosine Rank-16 LoRA QAT pushed **`Qwen2.5-7B|qat-center8`** to **`+0.003061` nats/token** (`PPL 8.4263`, `+0.31%` vs BF16, **`37.0×`** < `INT8-full`), clearing the joint `m = 12` Holm bar at **`+0.017386` (`Holm p = 0.00480` → `PASS`)**. On **`Llama-3.1-8B`**, Cosine Rank-16 LoRA reached **`+0.014970`** (`4.33×` < `INT8-full`). Because `k2 = 0%`, modeled R2 `B=4` HBM2 energy drops to **`17.3382 mJ/token`** — beating **both** INT8 (**`-3.23%`**) and BF16 (**`-47.67%`**).
  - **Brand-new `fresh_untouched_48` vs `SmoothQuant-INT8` & `FP8-E4M3` + GSM8K:** Zero overfitting! **`Llama-3.1-8B` `Log8-LoRA`** scored **`+0.004738`** (`+0.48%` PPL vs un-tuned BF16) — **`2.84×` < `FP8-E4M3`** (`+0.013449`), **`10.47×` < `INT8-full`** (`+0.049604`), **`13.16×` < `SmoothQuant-INT8`** (`+0.062361`). On 50-problem 4-shot GSM8K (`Llama-3.1-8B`), zero-grad **`SmoothLog8`** scored **`34/50` (`68.0%`)**, tying `SmoothQuant-INT8` (`34/50`), edging `BF16` (`33/50`), and beating `FP8-E4M3` (`27/50`, `54.0%`) by `+14.0` pp. **`Qwen2.5-7B` `Log8-LoRA`** scored **`+0.003265`** (`+0.33%` PPL vs un-tuned BF16, **`25.1×` < `SmoothQuant-INT8`** `+0.081871`, **`33.7×` < `INT8-full`** `+0.109977`). *(Mandatory disclosures — [ERRATA E-009](ERRATA.md): (1) `Log8-LoRA` is compared against un-tuned `BF16`; until a matched `BF16+LoRA` control exists on fresh data, part of the `Log8-LoRA` gain may come from the extra calibration-split training; (2) Qwen uncentered `bfloat16` eager generation broke `BF16` `7/50`, `SmoothQuant` `9/50`, and naive `FP8-E4M3` `PPL 53.4`/`0/50`, so Qwen GSM8K preservation is untested — Log8 Qwen solved `42–44/50` — and all `Log8 vs FP8-E4M3` & GSM8K comparisons rest strictly on `Llama-3.1-8B`.)*
- **[Physical AWS F2 Board Silicon — Both `B=1` Combo 1 & `B=2` URAM288 Dual-Context Weight Sharing](docs/research/R1_DIRECT32_LOG8_V2_B2.md)** · Private AFI `afi-0cdbcc68eb52d40b3` (`B=1` Combo 1, `r1_scope.critical_cdc = 0`, `0` R1 DSPs) passed **3/3** fresh-reload `f2.6xlarge` runs (`692 151649`, `96,672,352` HBM2 beats, median **`244.411 ms`** at `10 W` avg Vccint, `4.68×` slower than RTX 4090 `52.277 ms`). Migrating dual-context **`B=2`** (`direct32_log8_v2_b2`, `a131c9c`) from `1,477` `RAMB36E2` (`73.26%`) to `78 + 78` `URAM288` (`241` `RAMB36` = `11.95%`, `535,278` LUTs = `41.06%`, **`0` R1 DSPs**, **`0` R1 CDCs**, `0/0/0` R1 clock) **closed VU47P global timing cleanly (`WNS = +0.038 ns`, `WHS = +0.006 ns`, `WPWS = 0.000 ns`, `0` failing endpoints)** and **passed 3/3 physical `f2.6xlarge` reloads (`afi-0ce7db6bc73b6413c` / `agfi-047528b7765ee181a`)**: status `0x2f`, Context 0 `692 151649` + Context 1 `92 609` (**4 decisions** on the identical `96,672,352` weight beats), median **`335.676 ms`** (`33,507,980` cycles @ 100 MHz) = **`83.9 ms/decision`** (**`11.92 decisions/s`**, **`1.46×`** physical speedup over `B=1`, narrowing per-decision RTX 4090 ratio **`4.68× → 3.21×`**), **`9 W` avg / `13 W` max Vccint**, `0` PCIe/DMA/AXI errors.
- **[R2 `64×4` Physical SRAM P&R (Nangate45)](docs/research/R2_SRAM_PHYSICAL_PNR.md)** · Closed full OpenROAD physical P&R of `r2_cluster_v2` (`0 $mul`, `138` ICGs) + **`16 × fakeram45_512x64` (`64 KiB`)** on `1,240 × 1,240 µm` (`1.5376 mm²`) with **`0` DRCs**, **`0` antenna**, extracted SPEF **`Fmax = 159.19 MHz`** (`WNS +3.7181 ns`, `WHS +0.0541 ns`; ECO cut max-cap `28 → 1` at `-3.04 fF`, `0` slew/fanout), `630,690/630,690` VCD pins (`76.908 mW` issue), and `19.078 mJ/token` w/ 45 nm LP SRAM (`59.377 mJ/token` raw un-sleeped `fakeram45`, proving LP foundry SRAM is mandatory for MPW).
- **[Universal-Covering `EML.Covering`, Generalized R3 Complex Silicon & `R3-1b` Adversarial Audit](docs/research/R3_1B_OPTIMIZATION_AND_APPLICATIONS_DEBATE.md)** ([covering lift](docs/research/COVERING_LAWBOOK_LIFT.md) · [R3-1 PE](docs/research/R3_1_PE_PHYSICAL_PNR.md) · [E-008](ERRATA.md)) · Formalized two-sorted Riemann-surface covering semantics (`Sheet | Flat`) in [Covering.lean](lean/EML/Covering.lean) (`0` `sorry`, zero edits to `EML.Basic`); offline audit lifted **`668 / 675` (`98.96%`)** non-global laws (`7` confirmed counterexamples, [E-007](ERRATA.md)). Fair 4-way `8×1` broadcast-row 45 nm Nangate45 P&R (`R3-1b`, `0` DRC, `0` unannotated VCD pins, `$0`) plus zero-multiplier `flat_to_sheet_reenc` (`1,670 µm²`, `3.31 pJ/conv`): `row8_r3_q10_24b` (`14,764 µm²`, `3.652 pJ/CMAC`) beats `row8_int8_booth` **`1.353×` area / `1.538×` energy** and ties `row8_fp8_q10` (`15,580 µm²`, `3.757 pJ`); `row8_r3_q14_32b` (`18,551 µm²`, `4.678 pJ`) beats `row8_bf16_q14` **`1.778×` area / `1.726×` energy + `2×` bandwidth**. Cross-model audit (`Claude` + `Codex` + `Gemini`, [E-008](ERRATA.md)) retired radar/ultrasound/MRI/CGH/static-FNO claims and unanimously froze complex `R3` at `$0` research while prioritizing **`R2` Real-Log8 + `EML Certify`**.
- **[Preprint & Executive Suite](docs/paper/ZERO_MULTIPLIER_LOG8_TRANSFORMERS.md)** · Full paper ([main.pdf](docs/paper/main.pdf)), automated number audit ([verify_log8_paper_numbers.py](docs/paper/verify_log8_paper_numbers.py)), arXiv packager ([package_arxiv.sh](docs/paper/package_arxiv.sh)), investor deck ([INVESTOR_DECK.md](docs/executive/INVESTOR_DECK.md)), and costed pre-seed budget ([VENDOR_QUOTES_AND_ASK_BUDGET.md](docs/executive/VENDOR_QUOTES_AND_ASK_BUDGET.md)).

## R1 hardware & quantization · 20 December 2026

**[Hardware handoff](docs/research/R1_HARDWARE_HANDOFF.md)** · Both [SKY130 1×1 layouts](docs/research/R1_CHIP.md) passed local schematic matching (LVS) and expanded flat and hierarchical geometry checks with zero violations (`4,457 µm²` Log8-only, `9,932 µm²` paired Log8 + INT8, `+25 ns` setup slack at 25 MHz). The paired Log8 + INT8 design is the lead candidate for a 16-term dot-product test chip. Official shuttle checks, multi-corner timing and fabrication remain ahead.

The [repaired 256-row Nangate45 array study](docs/research/R1_ARRAY_ACTIVITY.md) (`0` unannotated pins, `0` electrical violations at 200 MHz) estimated **89.37 pJ/dot** for Log8 vs **96.58 pJ/dot** for INT8 (**7.47% lower**) and **152.53 pJ/dot** for our bounded BF16-input Q14 design (**41.41% lower**). On the smaller pin-driven paired SKY130 test chip, Log8 instead estimated **2.18% higher** energy than INT8 (`417.57 vs 408.67 pJ`). The workloads, parallelism, and controller overheads differ; all energy figures are single-corner gate-activity models.

**[Log8 vs INT8 model quality on DeepSeek-R1-Distill-Qwen-1.5B](docs/research/R1_LOG_EXPANDED.md)** (64 documents / 8,192 tokens): with **quantized weights and projection inputs (`W+A`)**, `Log8+A` lowered loss by **0.0395 nats/token** versus pilot `INT8+A` (95% paired CI `[-0.0565, -0.0221]`, winning `45/64` documents) and **0.0358 nats/token** versus `Sym127+A` (`44/64` docs), while costing `+0.0140` nats/token versus FP32. With weights alone, INT8 led overall. On the 512-token exact PE integer check ([R1_Q14_MODEL.md](docs/research/R1_Q14_MODEL.md)), `Log8 Q14` stayed within `+0.00385` nats of FP32 (`90.23%` top-1 agreement). A 96-question forced-choice probe ([R1_REASONING.md](docs/research/R1_REASONING.md)) was inconclusive due to choice-position bias.

**[Direct32](docs/research/R1_DIRECT32.md)** used all 32 HBM readers concurrently across 16 banks / 512 zero-DSP lanes (`30.71M` system / `32.28M` ATG simulated clocks for two decisions, bit-exact across all 56 layers and both full logits vectors) and met constrained 100 MHz core / 250 MHz HBM timing after routing (`+0.048/+0.001 ns`, 175/175 FIFO pointer bus-skew checks passed). **Board release remains on HOLD** pending [masked FIFO payload coverage](docs/research/r1_direct32/routed_fifo.md) (False Path 283 masks 71 channels; 340 negative paths in a uniform 2.222 ns stress test, 306 on ports 28–31), reset recovery, 130 split-enable RAM warnings, and clock-coverage signoff.

## Earlier results · 16 December 2026

**[R1 at fixed bandwidth](docs/research/R1_FIXED.md)** favors 64 lanes for the [first F2 integration](docs/research/R1_F2.md). Doubling to 128 saved 0.43% of simulated clocks on two decisions. Both variants preserved all layer and logit hashes with zero mapped DSPs. The [standalone 64-lane core](docs/research/R1_VIVADO.md) passed internal timing at 100 MHz. On [physical F2 hardware](docs/research/R1_CLOUD.md), the 50 MHz image returned both expected tokens in 11.371 s versus 52.28 ms on a 4090. All three board runs flagged a denied command (`0xaf`) despite correct arithmetic.

**[Infinity Information Algebra](infinity_algebra/README.md)** studies which asymptotic details survive cancellation. The isolated prototype includes a [paper draft](infinity_algebra/RESEARCH_PAPER.md), [benchmark](infinity_algebra/BENCHMARK_RESULTS.md), [EML tree search](infinity_algebra/EML_CONTEXTS.md) and [interactive sphere](infinity_algebra/sphere.html).

**[Parallel R1 simulation](docs/research/R1_PARALLEL.md)** completed two token decisions in 91.05 million cycles versus 173.86 million for the serial baseline. Shared attention and 128 projection lanes preserved all 56 layer outputs and both logit vectors. The 1.91× ratio assumes equal clocks and four times the available weight bandwidth. At fixed bandwidth, the estimated ratio is 1.15×.

**[DeepSeek-R1-Distill-Qwen-1.5B on EML](docs/research/DEEPSEEK_R1.md)** preserved 1,113/1,113 greedy choices across three chats and six raw completions in the signed-log CPU comparison. Fixed-point execution matched all 12 short decisions. The [32-lane HBM and stream RTL replay](docs/research/R1_HBM.md) matched the integer reference on five prompt positions and one cached step under host control. The [autonomous RTL simulation](docs/research/R1_SYSTEM.md) now executes two decisions with a hardware scheduler, arithmetic and external KV interface. The [full-block software study](docs/research/R1_SOFTWARE.md) found dense training faster on CPU and Radeon. See also the [packed inference kernels](docs/research/R1_BENCHMARK.md).

**[Earlier weight delivery and smaller EML lanes](docs/research/QWEN_FAST.md)** reduced simulated single-token projection cycles from 17,678,819 to 16,407,353 on the ideal Qwen replay. Both widths preserved logits exactly. The 32-lane bank used 11.15% fewer logic LUTs. Single-position stress tests with irregular memory responses regressed by up to 0.10% in aggregate, so shorter transfers remain opt-in.

**[64 multiplier-free lanes](docs/research/QWEN_WIDE.md) cut simulated prefill projection cycles by 43.97%** against the four-position 32-lane bank on `2+3=`. Both queued designs reproduced the original logits exactly. The additional lanes work on two prompt positions together, so single-token decode remains unchanged. [Timing checks](docs/research/QWEN_WIDE_TIMING.md) cover logic depth. Physical speed and power remain open.

**The multiplier-free bank now shares weights across four prompt positions.** In the four-token Qwen replay, [weight reuse](docs/research/QWEN_TILE.md) reduced prefill weight traffic by 68.48% and fixed-projection cycles by 5.83%. One-token decode still takes 17,678,819 bank cycles. [Matched timing and activity checks](docs/research/QWEN_TILE_TIMING.md) are ready for routing.

**Activation reuse cut simulated Qwen decode cycles by 17.22%.** The 32-lane EML bank needed 17,678,819 cycles for one cached step. A 32-lane conventional MAC bank using the same weights and memory ports needed 17,689,508. Both chose the same two tokens. The host still handles operations outside fixed projections. Physical speed and energy efficiency remain open.

[Activation reuse and conventional baseline](docs/research/QWEN_REUSE.md) · [HBM integration and stall tests](docs/research/QWEN_HBM.md) · [Offline weights](docs/research/QWEN_PREPACKED.md) · [Timing checks](docs/research/QWEN_HBM_TIMING.md)

[Fixed-point Qwen and lane measurements](docs/research/QWEN_FIXED.md) · [Legacy array controls](docs/research/LANE_ARRAY.md) · [Toy DeepSeek routing and attention](docs/research/V41_DEEPSEEK_EML.md)

[Read the ELI5 roadmap and lane evidence](docs/research/INFERENCE_ROADMAP.md) · [Resume from the handoff](HANDOFF.md)

[Pretrained Qwen comparison](docs/research/QWEN_EQUIVALENCE.md) tests signed-log inference across all 24 layers and reports fixed-point range limits.

[Matched Transformer training and hardware replay](docs/research/EQUIVALENCE.md) compares full model arithmetic and identifies a fixed-point saturation failure.

[Attention math and circuit checks](docs/research/ATTENTION_PARITY.md) trace the 14.6% example and verify the corrected LogMuP variant.

[Adaptive reasoning verdict](docs/research/ADAPTIVE_VERDICT.md) covers the predeclared test, natural-language failures, external Markdown memory and CPU scale runs.

[Recurrent retrieval and EML readout](docs/research/RECURRENT_MEMORY.md) tests multi-byte keys, predicted stopping, five-step paths and full-width sinh output.

[Combined memory and language experiment](docs/research/PARALLEL_MEMORY.md) tests variable offsets, competing digits and multi-step retrieval.

[Integrated memory trial](docs/research/INTEGRATED_TRIAL.md) compares four-layer Transformer, EML and gated memory models on CPU and Radeon.

[Teaching memory and reasoning](docs/research/TEACHING_TRANSFER.md) covers dataset licenses, measured byte budgets and transfer experiments on fresh formats and longer chains.

[Selective context](docs/research/SELECTIVE_CONTEXT.md) tests retrieval up to one million bytes, conflicting updates and patch routing.

[Learned memory reader](docs/research/MEMORY_READER.md) compares a trained byte lookup with simple parsers on corrections, misleading mentions and unfamiliar wording.

[Joint local comparison](docs/research/JOINT_LOCAL.md) tests language and retrieval on the same checkpoints and includes an AMD GPU training comparison.

[Five local experiments](docs/research/LOCAL_FIVE.md) compare language quality, retrieval, cached decoding and trainer memory traffic.

[LM research and context audit](docs/research/LM_LEVERAGE.md) explains the retrieval failures, the evidence for testing a hybrid output layer and the proposed local experiments.

[Updated benchmarks and limitations](docs/EML_BENCHMARKS.md) cover the Campaign IV pilot, measured GPU rendering times, panoramic vision and FPGA timing.

## v2.0.0 Highlights — Zero-Multiplier Training Silicon (Track B1+B2), 100M EML-LM Chinchilla Scaling Law (Track B3) & AWS F2 FPGA Architecture

All Track B silicon cores, FPGA scalability models, and `504`-checkpoint GPU scaling laws were built and adversarially cross-audited across three distinct model families (`Claude`, `Codex/GPT`, and `Gemini Neon`; see [multi-agent-debate-ensemble](.agents/skills/multi-agent-debate-ensemble/SKILL.md)). Full proof & honest caveats: **[`experiments/EML_LM_TRACK_B_SILICON_AND_SCALING_LAW_PROOF.md`](experiments/EML_LM_TRACK_B_SILICON_AND_SCALING_LAW_PROOF.md)** and **[`hardware/eml_fpga/FINAL_FPGA_DEBATE_AND_SCALABILITY_REPORT.md`](hardware/eml_fpga/FINAL_FPGA_DEBATE_AND_SCALABILITY_REPORT.md)**.

| Track | Deliverable | Epistemic Grade | Key Verified Result |
| :--- | :--- | :--- | :--- |
| **Track B1** | On-Chip Backward EML Adjoint + Shift-Only AdamW + Fused-LSE RTL ([`hardware/eml_training/`](hardware/eml_training/)) | `VERIFIED_CXXRTL` + `YOSYS_XCUP` + `NEXTPNR_ECP5` | **`0` `*` operators, `DSP48E2 = 0`, `MULT18X18D = 0`**: Signed-LNS tape core (`CPI = 1.0039`, `70.42 MHz` routed on `ECP5-85F`, `5,120/5,120` bit-exact words, `7.92x` loss drop); Binary32 `24`-ctx Barrel-SIMD core (`103,168/103,168` bit-exact words, `22.11x` loss drop); **Fused-LSE 1-cycle/term lane** (`2,203` LUTs/lane -> projected `364` lanes/`VU47P`, **`42.46x` simulated cycle ratio** against an atomic EML proxy) |
| **Track B2** | `460 GB/s` HBM2 AXI4 Burst Streamers + Integrated B1+B2 Multi-Tile Trainer ([`integrated_b1_b2/`](hardware/eml_training/integrated_b1_b2/)) | `VERIFIED_CXXRTL` + `YOSYS_XCUP` | **`DSP48E2 = 0`**: `8` OoO `ARID`s (`>= 99.98%` compute overlap, `0` `4 KB` AXI violations across `1,023,810` beats), `647` Laguna SLL wires/SLR boundary (`2.81%`), and **`16` full 2-tile HBM2-resident scalar-chain steps (`262,144` words/step -> `0` mismatches, `16.65x` monotone loss drop)** *(Vivado VU47P `Fmax = 114.97 MHz`, separate from full Transformer training)* |
| **Track B3** | **`100M`-Parameter `EML-LM` Chinchilla Scaling Law** ([`experiments/eml_lm_scaling/`](experiments/eml_lm_scaling/)) | `EMPIRICAL_504_GPU_CKPTS` + `3_FAMILY_AUDIT` | **Campaign I (`252` ckpts)** proved `1.4e-7` median `ShiftAdamW` parity across `25K..100M` while exposing naive `Signed4` Gibbs delocalization (`100%` `Q/K` gradients `< eps_AdamW`). **Campaign II (`252` ckpts, `25K..100M`, `D <= 1.05M`)** introduced zero-multiplier hyperbolic `LogMuP_PureEML_LM`, establishing 2D Chinchilla scaling: **`LogMuP_PureEML_LM`** $L(N,D)=1.480+1.956/N^{0.1853}+45.33/D^{0.3046}$ ($R^2=0.9766$, `100M` holdout RMSE `0.0376` nats); **`LogMuP_PureEML_LM_ShiftAdamW`** $L(N,D)=1.553+2.033/N^{0.1890}+59.20/D^{0.3322}$ ($R^2=0.9814$, `100M` holdout RMSE `0.0306` nats); **Shift-AdamW equivalence** $\Delta\alpha=+0.00371$, 95% CI $[-0.0195,+0.0349]$ (`within_margin=true`, wins `47/84` pairs). *(Honest caveat: tuned midrange dense Transformers still score `~0.18-0.21` nats lower at `1.6M-6.4M`; see [r3_claude_independent_b3_audit.json](experiments/eml_lm_scaling/debate/r3_claude_independent_b3_audit.json) and [Campaign IV pilot](docs/EML_BENCHMARKS.md).)* |
| **AWS F2 FPGA & Silicon Frontier** | `champion_v2` `45`-bit/`URAM288` AWS F2 RTL & `7nm` ASIC Model ([`hardware/eml_fpga/`](hardware/eml_fpga/)) | `YOSYS_XCUP` + `ANALYTICAL_HARDWARE_MODEL` | **3D rendering** — [RTX 4090 measurements](docs/EML_BENCHMARKS.md) show an 8.21× speedup within the EML renderer from changing precision. F2 throughput and costs remain projections. **100M LM training projections** — `364`-lane Fused Mode-2 cuts `VU47P` time `33.9x` over atomic EML (`1.33h` vs `45.0h`); **`7nm` `16,384`-lane Fused-EML ASIC** projects **`17.37s`, `1,604 J` (`4.9x` < GPU), `$0.00217` (`3.6x` < GPU)** (analytical fixed-workload model, not equal-quality measured silicon) |
| **Continuous `eml-core-rs` & RunPod Campaign** | Multiplier-Free Continuous Transformers, JEPA Robot MPC & 3D RTX ([`RUNPOD_10USD_CAMPAIGN_REPORT.md`](experiments/RUNPOD_10USD_CAMPAIGN_REPORT.md)) | `EMPIRICAL_GPU` + `PROVED_LEAN4` (`ContinuousModels.lean`) | Native multiplier-free `EML-LM`, stochastic JEPA robot MPC, `256x256` 32-Gaussian RTX ray-tracer, `Q8.20` LNS stress tests, and Gate-0 positive-cone & GR syzygy audits |

### Verify Track B Silicon, FPGA & Scaling Suites Locally
```bash
# 1. Track B1 + B2 + Fused-LSE + Integrated HBM2 Trainer + B3 Scaling Harness (116 tests)
.venv/bin/pytest -q \
  tests/test_b1_claude_lns_backward.py tests/test_b1_gpt_barrel_backward.py tests/test_b1_gpt_cross_review.py \
  tests/test_fused_lse_unit.py tests/test_fused_lse_cross_review.py \
  tests/test_b2_claude_hbm_streamer.py tests/test_b2_claude_cross_review.py \
  tests/test_b2_neon_hbm_ring.py tests/test_b2_gpt_cross_review.py \
  tests/test_integrated_b1_b2_training.py \
  tests/test_eml_lm_scaling_harness.py tests/test_fast_lse_and_b3_runner.py tests/test_logmup_pure_eml_lm.py

# 2. AWS F2 FPGA v2 Shell & Scalability Suite (36 tests)
.venv/bin/pytest -q tests/test_aws_f2_v2_shell.py tests/test_aws_fpga_f2_runner.py tests/test_champion_v2_cores.py tests/test_eml_fpga_scalability.py

# 3. All 12 EML-Based Products End-to-End
.venv/bin/python "EML-based Products/verify_all_products.py"

# 4. Compiled Lean 4 Axiom Audit across all 167 modules
(cd lean && lake build EML && lake env lean --run scripts/AxiomAudit.lean)
```

---

### What Is Formally Proved vs. Certified vs. Empirically Tested
- **Lean 4.19.0 (`PROVED_LEAN4`, `5,262` user-facing declarations — `4,793` theorems and `469` definitions; `5,657` gated declarations, `14,522` total — across all `167` modules imported by [`lean/EML.lean`](lean/EML.lean)):**
  - The count and axiom check are derived directly from the compiled build by [`lean/scripts/AxiomAudit.lean`](lean/scripts/AxiomAudit.lean) (also enforced in CI), which verifies **zero violations**: no dependency on `sorryAx`, `native_decide` (`Lean.ofReduceBool`), or any axiom beyond `{propext, Classical.choice, Quot.sound}`, and zero modules missing from the `EML` aggregate. Compiler-generated auxiliaries and private declarations are excluded from the user-facing count (making `5,262` a lower bound on total declarations). Earlier text-scan/release figures (`3,864`, `4,077`, `4,297`, `4,382+`) are superseded.
  - About **72%** of user-facing declarations (`3,788` theorems) are machine-generated EML algebraic rewrite identities (`Laws`, `LawSchemas`, `LawsI`, `LawsISchemas`, `Laws7`, `Laws7Schemas`, `CrackedLaws`, `ProposedLaws`, `OvernightLaws`, `RunPod2HLaws`, `BigDagLaws`); the remaining `~1,474` comprise structured/hand-written proofs and definitions including [`EML.TreeN`](lean/EML/TreeN.lean), [`EML.DiscoveredMathRun`](lean/EML/DiscoveredMathRun.lean), [`EML.GRQuantumIdentities`](lean/EML/GRQuantumIdentities.lean), [`EML.GRKerrSpacetime`](lean/EML/GRKerrSpacetime.lean), [`EML.GRToroidalBounce`](lean/EML/GRToroidalBounce.lean), [`EML.GRWaveBKLSpacetime`](lean/EML/GRWaveBKLSpacetime.lean), [`EML.ContinuousModels`](lean/EML/ContinuousModels.lean), [`EML.BilinearKernels`](lean/EML/BilinearKernels.lean), [`EML.BilinearFrontier`](lean/EML/BilinearFrontier.lean), [`EML.HeldKarp43`](lean/EML/HeldKarp43.lean), [`EML.DalesZelazko`](lean/EML/DalesZelazko.lean), [`EML.HardyLittlewood`](lean/EML/HardyLittlewood.lean), [`EML.RHDomainCheck`](lean/EML/RHDomainCheck.lean), [`EML.RHLagariasBounds`](lean/EML/RHLagariasBounds.lean), [`EML.RHPrimeBlocks`](lean/EML/RHPrimeBlocks.lean), [`EML.RHBlockFamilies`](lean/EML/RHBlockFamilies.lean), [`EML.RHTwoAdic`](lean/EML/RHTwoAdic.lean), [`EML.MonotoneIntervals`](lean/EML/MonotoneIntervals.lean), [`EML.Compact`](lean/EML/Compact.lean), [`EML.Operators`](lean/EML/Operators.lean), [`EML.Programs`](lean/EML/Programs.lean), and [`EML.ForAll`](lean/EML/ForAll.lean), alongside `18` standalone safety-foundry theorems in [`EML-based Products/eml-safety-foundry/`](EML-based%20Products/eml-safety-foundry/).
  - Among the 12 real-world packages below, **`eml-fast-bilinear`** (11 denominator-cleared algebraic identities proved over any `CommRing R` in `EML.BilinearKernels` using only `[propext, Quot.sound]`; `cmat2_21mult` and `quat_8mult` C99/Verilog/R1CS checked), **`eml-safety-foundry`** (18 Lean theorems), and **`eml-fhe-zk-accelerator`** (bilinear identities) carry direct Lean 4 proofs (`sorry = 0`); the remaining packages are verified via 256-bit Arb interval arithmetic, Stim/PyMatching, SPICE MNA, C99 (`-Werror`), and Verilog/CXXRTL simulation as labeled below.
- **Prior Work & Attribution:** Many algebraic and numerical schemes synthesized or compiled here recover or build on classical literature: **Strassen (1969)**, **Winograd / Toom–Cook**, **Laderman (1976)**, **Hopcroft–Kerr (1971)**, **Howell–Lafon**, **Makarov (1986)**, **Rosowski (2019)**, **Kauers–Moosbauer (2022)** flip-graph rank search, **Omelyan–Mryglod–Folk (2002)** / **Blanes–Moan (2002)** / **Yoshida (1990)** / **Suzuki (1990)** symplectic splittings, **Tomita–Svore / Gidney** rotated surface-code scheduling, **Montanaro–Jozsa–Mitchison (2015)** / **Ambainis (2013)** exact quantum query complexity, **Yang et al. (2022)** `muP`, and **Hoffmann et al. (2022)** Chinchilla scaling (see [Related work](#related-work) and [`docs/references.bib`](docs/references.bib)). Every claim carries an explicit epistemic grade in [`TRUST_BOUNDARY.md`](TRUST_BOUNDARY.md), and bugs caught during development are logged in [`ERRATA.md`](ERRATA.md) and [`EXPERIMENT_EML_KILLTEST_REPORT.md`](EXPERIMENT_EML_KILLTEST_REPORT.md).

## Ready-to-Use Real-World Packages ([`EML-based Products/`](EML-based%20Products/README.md))

| # | Package | What It Solves | Epistemic Grade | Key Verified Result |
| :-: | :--- | :--- | :--- | :--- |
| **1** | **[`eml-integrators`](EML-based%20Products/eml-integrators/README.md)** | Drop-in symplectic, MLIP autodiff-HVP (`FG-4A`), stiff HMC & quantum Trotter integrators (ASE / Qiskit / PennyLane) | `CERTIFIED_ARB_256B` (order residuals) + `EMPIRICAL_BENCHMARK` | `EML-5S` (5-stage): **8.84×** lower 8q TFIM error & **3.22×** lower 6q Heisenberg error than 5-stage Suzuki-4 (`EML-4S` is 4-stage, ~1.02× Suzuki-4 on TFIM); `EML-RKN-4S`: **1.35×** vs PEFRL; `EML-O6-9S`: **2.04×** vs Yoshida-6. *(Comparator caveat: equal-cost benchmarks vs Omelyan–Mryglod–Folk 2002, Blanes–Moan 2002, and Morales et al. 2025 remain pending.)* |
| **2** | **[`eml-fast-bilinear`](EML-based%20Products/eml-fast-bilinear/README.md)** | **13** depth-1 fast bilinear kernels for **FPGA/ASIC Verilog**, **ZK-SNARK/R1CS (Circom/Arkworks)**, & **FHE/MPC** | **`PROVED_LEAN4`** (11 kernels in `EML.BilinearKernels`) + C99/Verilog/R1CS | **164k** C99 + **1,640** Icarus Verilog + full-width signed RTL wraparound checks (`test_rtl_widths.py`); **BN254 R1CS** `335→197` (**-41.19%**); Yosys Xilinx (pre-width-fix RTL) `Cl(3,0)` `256→96` DSP48E1, `Sym_4` `64→44`, `3×3@3×3` `27→23`. *(Note: Lean proves 11 denominator-cleared identities over `CommRing R`; symmetric-input counts are not comparable to general non-commutative Laderman/Strassen.)* |
| **3** | **[`eml-certify`](EML-based%20Products/eml-certify/README.md)** | Production CLI, CI gate, IEEE-754 `bf16`/`fp16` ULP certifier & minimax `exp` synthesizer (C99 & Triton) | `CERTIFIED_ARB_256B` + `EXHAUSTIVE_BF16/FP16` | Certifies **8** ML/DSP/QSVT kernels (`tanh_gelu <= 4.80e-4`), catches `E-001`/hidden poles/Lean `sorry`, emits C99 & `@triton.jit`. *(Phase 0 historical Triton study stopped under Rule 2 `INSUFFICIENT_EVIDENCE`; see [PILOT.md](EML-based%20Products/eml-certify/PILOT.md).)* |
| **4** | **[`eml-qec-scheduler`](EML-based%20Products/eml-qec-scheduler/README.md)** | Dropout-aware rotated surface code Stim distance verifier & `stim` + `pymatching` QEC benchmark | `STIM_EXACT_GRAPHLIKE_DISTANCE` + `STIM_MC` (not Lean-proved) | `d=7` (`97` active qubits on `105q` Willow grid): Stim exact `d_stag=7` vs `d_naive=4` (`d_eff=3` under central `q24` dropout) |
| **5** | **[`eml-quantum-circuits`](EML-based%20Products/eml-quantum-circuits/README.md)** | Executable OpenQASM 3.0 Willow-routed circuits & 256-bit Arb exact query speedups (`n=3..6`) | `CERTIFIED_ARB_256B` (not Lean-proved) | **23** Arb-certified exact speedups (`11/11` `n=3`, `6/6` `n=4`, `3` `n=5`, `3` `n=6` `2.0×`); Bell **11 CZ**, 64q QSVT **199 CZ** (`CosSim=0.99897`). *(Prior work: `n=3` exact algorithms and `n≤4` SDP census appear in Montanaro–Jozsa–Mitchison 2015; contribution here is Arb certification and QASM compilation.)* |
| **6** | **[`eml-quant`](EML-based%20Products/eml-quant/)** | Rust high-speed engine (`eml-core-rs`), Arb-certified Black-Scholes/Greeks C99 (`6.27M` fp32 / `5.94M` fp64 opts/s), Heston/HMC & purged-DSR | `CERTIFIED_ARB_256B` + `SYNTHETIC_MARKET_BENCHMARK` | `Phi`/`exp`/`log` Arb-certified (`fp64 <= 2.91e-11`); `EML-5S` beats Verlet `7,000×` on Heston splitting (`9/9` pytest; no live trading edge claimed) |
| **7** | **[`eml-syzygy-sensor`](EML-based%20Products/eml-syzygy-sensor/)** | Calibration-free nuisance-canceling sensor front-end (MRI `R2`, NDT `beta`, GW Kerr Ringdown) + ANSI C99 header | `CERTIFIED_ARB_256B` + `SIMULATED_FORWARD_MODEL` | Exact nullspace + SVD syzygy miner (`dS/dnu = 0`), `0 ulp` across **150k** C99 frames (`14-119 ns/frame`, `18/18` pytest) |
| **8** | **[`eml-safety-foundry`](EML-based%20Products/eml-safety-foundry/)** | Rung-5 proof-carrying safety foundry for Radiation Oncology `BED`, Tokamak `VDE`, and Spacecraft powered descent | **`PROVED_LEAN4`** (`18` thms) + `CERTIFIED_ARB_256B` + C99 | Arb Gate-0 scanner catches hidden `x=3/8` pole missed by 10k float probes; **18** zero-`sorry` Lean theorems bound to C99 (`44/44` pytest; no clinical/deployment safety claim) |
| **9** | **[`eml-fhe-zk-accelerator`](EML-based%20Products/eml-fhe-zk-accelerator/)** | Ring-LWE CKKS/BFV encrypted ECG/genomic inference & exact BN254 R1CS prover using Lean-proved bilinear EML kernels | **`PROVED_LEAN4`** + `EXACT_BN254_R1CS` + `RING_LWE_CKKS` | Cuts CKKS `ct_mul` `155→88` (**-43.23%**, `1.64×` speedup vs equal-depth `naive_pow2`) & BN254 R1CS `156→89` (**-42.95%**, `21/21` pytest) |
| **10** | **[`eml-matter-phototherapy`](EML-based%20Products/eml-matter-phototherapy/)** | Vulkan `fp64` Fusion-alloy Frenkel-defect phase designer & Inverse Photodynamic Cancer Therapy (`PDT`) optimizer | `CERTIFIED_ARB_256B` + `MEAN_FIELD_RATE_THEORY` | **3,072** Vulkan `fp64` trajectories (`2.27e-13` parity) + joint 2D Arb-certified PDT windows (`1,289→784` shared gates, `19/19` pytest; exploratory reduced models) |
| **11** | **[`eml-translinear-analog`](EML-based%20Products/eml-translinear-analog/)** | SPICE `.cir` subcircuit compiler & nonlinear Ebers-Moll/EKV MNA solver + analog-vs-digital kill-test | `ANALYTICAL_DEVICE_MNA_SIMULATION` + `CERTIFIED_ARB_256B` | Proves Gate-0 positive-current silicon law & `V_OS/V_T` `<= 7.0` ENOB cap; direct 1-cell/gate lost 4/4 to digital, isolating analog to shallow pre-ADC front-ends (`23/23` pytest) |
| **12** | **[`eml-debate-ensemble`](EML-based%20Products/eml-debate-ensemble/)** | Multi-agent adversarial counterargument ledger, Rung-5 falsification-weighted veto scorer & multi-substrate chip router | `CERTIFIED_ARB_256B` oracle + `BOUNDED_FINITE_CHECK` | Defeats 5-agent correlated pole hallucination (`8.5e5 → 2.22e-16`), cuts stiff-law error `177×`, adjudicates 6-agent chip debates (`23/23` pytest) |

See [`EML-based Products/MULTI_AGENT_DEBATE_AND_CHIP_ARCHITECTURE.md`](EML-based%20Products/MULTI_AGENT_DEBATE_AND_CHIP_ARCHITECTURE.md) for the full 6-agent cross-verification audit and chip architecture synthesis.

---

## Research Background: Gödel-indexed tokenization for mathematical language models

Kartar AI Labs explores how far a mathematical language can go with one binary
operation, `eml(a, b) = exp(a) − Log(b)`, and the constant `1`. For example,
`eml(x, 1)` computes `exp(x)` because `Log(1) = 0`. Giving that tree an integer
ID lets the registry store it, a search reuse it, and a verifier reconstruct
the exact expression that a claim concerns. The choice of principal complex
logarithm matters even for simple expressions. At a negative real argument,
the side of the branch cut can change a result by `2πi`.

## The experiments at a glance

| Experiment | What we accomplished | Evidence |
|---|---|---|
| [1 · Represent expressions](#experiment-1) | Built an ordered binary tree language, complex evaluator and recursive neural encoder producing a 256-dimensional vector. | [Implementation tests](tests/test_substrate.py) |
| [2 · Search small trees](#experiment-2) | Enumerated 3,873 trees under a depth and size cap. Found 3,540 numerical classes and rediscovered 11 of 14 reference functions. | [Sweep](experiments/exp2_results.json) |
| [3 · Give each tree an ID](#experiment-3) | Registered the 3,540 canonical representatives in SQLite with deterministic, decodable Gödel IDs. Eleven had reference names. | [Registry snapshot](experiments/exp3_registry_summary.json) |
| [4 · Reach depth six](#experiment-4) | Reused subtree evaluations to reach 261,876 classes in the bounded sweep. Recovered `x − 1` and `ln(ln x)`. | [Depth-five run](experiments/exp4_phase5_summary.json) · [depth-six run](experiments/exp4_phase6_summary.json) |
| [5 · Search backwards](#experiment-5) | Recovered a known depth-four target from its numerical signature. Established where integer storage for deeper tree IDs overflows. | [Inverse search](experiments/exp5_gate1_output.log) · [ID capacity](experiments/exp5_gate2_output.log) |
| [6 · Match two subtrees](#experiment-6) | Found constructions for `x + 1` in 13 operations and for multiplication, division, reciprocal and squaring in eight each, on the domains of their gadgets. | [Two-round search](experiments/exp6_mitm_summary.json) |
| [7 · Bound construction sizes](#experiment-7) | Combined a Lean-checked 13-operation construction for `x + 1` with a numerical search excluding smaller trees under the recorded evaluation limits. | [Bounds](experiments/exp7_bounds_summary.json) · [Lean constructions](lean/EML/Compact.lean) |
| [8 · Discover laws](#experiment-8) | Through six internal nodes over `{1,x,y}`, 6,809 candidate identities survived the filters. Rule selection retained 116 rules, or 66 with schemas. Adding `i` gave 6,718 survivors and 113 rules with schemas. | [Two-variable run](experiments/exp8_laws_n6_xy_summary.json) · [imaginary-leaf run](experiments/exp8_laws_n6_xi_summary.json) |
| [9 · Toward a four-token language model](#experiment-9) | Built the corpus (every tree over `{1,x}` to 8 internals, 862,118 trees). On unseen, larger functions a compositional tree encoder finds a verified tree at a median of 34 candidates (cost order: 175,718). A four-token decoder trained on size ≤ 6 solves 92% of unseen size-7 functions, and after two generate → verify → retrain rounds 74% of size-8 ones, within 10,000 candidates. | [Evaluation protocol](CLAUDE.md) |

## What the later studies added

| Study | Accomplishment | Recorded result |
|---|---|---|
| Branch audit | Re-evaluated the constructions for `i`, `−i` and `π` with explicit branch tracking. The rerun preserved the reported Experiment 7 bounds. | [Gate 0 audit](experiments/exp8_gate0_summary.json) |
| Vocabulary and cross-reference | Counted repeated subtrees as shared gates, learned reusable macros and checked all 152 evaluable equalities in the selected Fungrim sample. | [Vocabulary](experiments/exp8_vocabulary_summary.json) · [Fungrim audit](experiments/exp8_crossref_summary.json) |
| Families and fixed points | Lean proved 112 of 115 nontrivial finite sum/product identities and the fixed-point equations for Ω, ln 2, 1/2, φ and √2. Lean proves the program computes the Lagarias gap for all positive integers. The older compact circuit fails its domain check at n=3. | [Family laws](experiments/exp8_family_laws_summary.json) · [Fixed points](#fixed-point-searches) · [RH experiment](experiments/exp8_rh_eml_summary.json) |
| Exact sectors | Derived the angular region for a recurring exp/log cancellation. For the sine example Lean proves equality throughout the stated sector, including the lower endpoint. | [Sector result](experiments/exp8_sector_domains_summary.json) |
| [Operator ladder](#operator-ladder) | Built total real addition and subtraction, floor, a recurrent construction converging to Γ under its hypotheses, the two-point DFT and a Gaussian Fourier pair. | [Operator checks](experiments/ladder_operators_summary.json) · [Γ theorems](lean/EML/LadderGamma.lean) |
| [Dictionary circuits](#dictionary) | Compiled 678 of 2,230 Fungrim equalities. Sharing subtrees reduced 27,910 separate gates to 5,014 across the dictionary. | [Compiler run](experiments/dictionary_circuits_summary.json) · [Minimum-size comparisons](experiments/dictionary_minimal_summary.json) |
| [Classical hardware](#hardware) | Simulated and synthesized real and complex fixed-point gates. At 32 bits the real design used 1,753 combinational gates and 91 flip-flops, the complex design 4,266 and 206. | [Hardware measurements](experiments/hw_eml_gate_summary.json) |
| [Reversible oracle](#quantum) | Built a real fixed-point circuit that retains its inputs and clears its workspace. Errors are now certified against Arb balls, exhaustively at 10 bits (307,111 inputs). At 24 bits with eight guard bits: 130,270 Toffolis, 11,979 qubits after workspace reuse (from 37,914), worst error 2.74 ulp over 65,548 inputs. | [Sweep](experiments/quantum_eml_gate_summary.json) |
| [Transformer arithmetic](#transformer) | Compiled a 44-input block into 1,967 compact or 10,613 zero-safe EML gates. The latter matched float64 within a scaled error of 3.3e-16 over five trials, and each output is a certified Arb ball (radius ≤ 6e-44). Lean checks the primitive and GELU contracts. | [Block trials and proof bindings](experiments/transformer_circuits_summary.json) |
| [Circuits and ball arithmetic](#circuits) | Stored trees as hash-consed DAGs in flat arrays and evaluated them with Arb balls (python-flint), giving certified enclosures. Ramanujan's series for π compiled to 3,335 shared gates for 30 terms, 239 certified digits. | [Benchmark](experiments/circuit_benchmark_summary.json) · [Ramanujan](experiments/ramanujan_pi_summary.json) |
| [Primal and dual](#lie) | Forward and reverse derivatives on any circuit. The 10,613-gate block's gradient passes the transposition test to 4e-24. The algebras su(2)…su(6) and their structure constants come out of group circuits by dual numbers, to 1e-54. | [Lie and dual run](experiments/lie_dual_summary.json) |
| [Matrix products as gates](#lie-compile) | Compiled whole SU(n) elements into one circuit. Four reductions cut SU(6) from 85,132 to 50,662 gates, all matching Arb's matrix exponential. | [Ablation](experiments/lie_compile_summary.json) |
| [Symmetries](#symmetry) | 17 Lean theorems on the operator's symmetries (periodicity, translation, conjugation, the exp/Log swap). Conjugation fixes every rule; mirroring pairs 28 of them. | [Notes](experiments/exp8_symmetry_notes.md) · [Lean](lean/EML/Symmetry.lean) |
| [Operators](#operators) | Added the non-commutative layer: apply (substitution), d/dx, multiplication by x. `[X, P] = i`, the Weyl relation and the harmonic oscillator (n ≤ 7) hold on EML states; qubit gates are substitutions, and CHSH reaches 2√2 with non-commuting observables, 2 with commuting ones. Lean proves the tree derivative rule and `[X, P] = i`. | [Run](experiments/quantum_operators_summary.json) · [Lean](lean/EML/Operators.lean) |
| [Apply on sums, RH, Γ, integrals](#apply) | One EML step map plus log₂ n apply nodes replaces a flat circuit: Ramanujan's 30-term π in 572 (was 3,335), the Lagarias/RH quantity at n = 64 in 480 (was 93,970), Γ at 1,024 steps in 80, Simpson with 128 panels in 473 (flat 22,235). Values unchanged. | [Run](experiments/apply_compression_summary.json) |
| [Apply programs in Lean; RH as a program](#programs-lean) | Programs (a step substitution, init, readout) have a Lean semantics: the flat tree equals the iterated step, and composing by squaring builds the same tree. A fixed-size program computes Lagarias's `L_n` exactly for every n ≥ 1, and Lean proves "every `L_n` ≥ 0" ⇔ Lagarias's criterion (Lagarias's own equivalence with RH is not formalized). | [Lean](lean/EML/Programs.lean) |
| [Where "for all" lives](#forall) | The identity judgement is the universal quantifier. Lean proves a Π₁ sentence (∀ integers, P ≠ 0) is one identity `exp(log G(x)) = G(x)` over the reals; combined with the Davis–Matiyasevich–Robinson encoding of RH as a Π₁ sentence (not formalized here), RH would be one EML identity. False Π₁ identities pass all 1,000 random probes and fail only at integer points. | [Lean](lean/EML/ForAll.lean) · [Run](experiments/forall_identity_summary.json) |
| [v1.6.0 · Rust/Vulkan GPU Core, 3-Layer Math IR, 4D GR Spacetimes & Script of Emergence](docs/FULL_RUN_DISCOVERY_AND_EMERGENCE.md) | Pure-Rust `DagArenaN` + zero-crate Vulkan/CUDA `fp64`/`int64` GPU engine; 3-layer Math IR + 4 Anti-Circle rules + blind `32/32` MITM decoder; noncommutative $M_2(\mathbb{C})$ law transfer (`35` Lean thms); 4-track 4D General Relativity formal suite (`129` Lean thms across charged/bounce horizons, rotating Kerr Chern–Pontryagin $K^2+P^2=144s^4/\Sigma^6$ & rotating throat syzygies, toroidal Painlevé–Gullstrand white-hole exit & cyclic rays, and 4-coord Brinkmann pp-wave VSI + Kasner $t^4K=-16p_1p_2p_3$ / BKL); Materials, Radiation & 5-Rung Script of Emergence (`35.28%` shared gate savings + 1,024-trajectory Vulkan Rung-4 $\to$ Rung-5 phase diagram). | [Report](docs/FULL_RUN_DISCOVERY_AND_EMERGENCE.md) · [Core Flowcharts](docs/CORE_TREE_AND_GODEL_CARDS.md) |
| [v2.0.0 · Zero-Multiplier Training Silicon (B1+B2), 100M EML-LM Chinchilla Scaling Law (B3), AWS F2 FPGA & 12 Products](experiments/EML_LM_TRACK_B_SILICON_AND_SCALING_LAW_PROOF.md) | Track B1 backward EML adjoint + Shift-Only AdamW + `42.46x` Fused-LSE RTL (`DSP48E2=0`, `MULT18X18D=0`); Track B2 `460 GB/s` HBM2 AXI4 streamers + 16-step integrated B1+B2 trainer (`0` mismatches); Track B3 `504`-checkpoint `25K..100M` GPU scaling law proving `LogMuP_PureEML_LM` 2D Chinchilla scaling ($R^2=0.981$, `100M` holdout RMSE `0.031` nats) and hardware `ShiftAdamW` exponent equivalence ($\Delta\alpha=+0.00371$); AWS F2 `champion_v2` FPGA shell (projected speedups on high-precision physics and rendering workloads); 6 new real-world EML products (`12` total) cross-audited across `Claude + Codex + Gemini Neon`. | [Track B Proof](experiments/EML_LM_TRACK_B_SILICON_AND_SCALING_LAW_PROOF.md) · [FPGA Report](hardware/eml_fpga/FINAL_FPGA_DEBATE_AND_SCALABILITY_REPORT.md) · [6-Agent Chip Debate](EML-based%20Products/MULTI_AGENT_DEBATE_AND_CHIP_ARCHITECTURE.md) |
| [v2.1.0 · R1 SKY130 Silicon, Nangate45 Activity, Direct32, Log8 W+A & Complete Lean Audit](docs/research/R1_HARDWARE_HANDOFF.md) | Both SKY130 1×1 dot-product layouts passed local LVS and flat/hierarchical DRC (`0/0`); Nangate45 256-row array estimates `7.47%` lower energy/dot for Log8 vs INT8 (`41.41%` vs BF16-Q14) while paired SKY130 reverses (`+2.18%`); DeepSeek-R1 8,192-token study shows `Log8+A` beats `INT8+A` by `0.0395` nats/token; Direct32 meets constrained 100 MHz routing (`HOLD` on FIFO payload/CDC/RAM signoff); all `167` Lean 4 modules imported into `lean/EML.lean` (`5,262` user-facing decls, `0` violations via compiled `AxiomAudit.lean`); verified compiler rewrites, hardware feedback, mining feedback, and commercial workflow added. | [Hardware Handoff](docs/research/R1_HARDWARE_HANDOFF.md) · [Log8 Quality](docs/research/R1_LOG_EXPANDED.md) · [Commercial Portfolio](EML-based%20Products/COMMERCIAL_PORTFOLIO.md) |

**How to read the numbers.** Depth counts the longest path. Internal-node count
charges each EML operation in a written tree. A DAG gate count charges a repeated
subexpression once. Hardware logic gates and reversible Toffoli gates count
operations *inside* a fixed-point EML implementation. For identities, a probe
match is numerical evidence. Derivability records what the rewrite engine
reached within its budget. A Lean theorem establishes the statement on its
specified domain. Search bounds carry their library, precision and pruning
limits. [Findings and evidence grades](DISCOVERIES.md)

## Run the project

From the repository root with Python 3.11 or newer:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]' mpmath
python -m experiments.exp2_depth4_sweep --out /tmp/eml-depth4.json
```

The depth-four sweep writes its report to `/tmp/eml-depth4.json` with this command. To explore existing results, run
`python -m eml.dashboard` and open <http://127.0.0.1:8765>. Run Python tests
with `python -m pytest -q`. PyTorch is used by the neural encoder and the tensor
search. Lean 4 and mathlib are pinned in the verifier project. Once its dependencies
are installed, run `lake build` in `lean/`. Hardware synthesis uses additional
tools listed in its experiment section. [Verifier setup](lean/README.md) ·
[Dashboard guide](#discovery-dashboard) · [Open experiments](FUTURE.md)

---

## Discovery Frontiers & Public Audit Suite (Experiments 10–29)

Beyond the initial EML symbolic regression experiments (1–9 below), this repository includes formal 256-bit Arb, RunPod GPU, Clifford/Willow-105Q, Molecular Dynamics, Algebraic Complexity, and Lean 4 governance pipelines:

| Track / Module | Key Result | Trust / Epistemic Grade | Artifact / Link |
| :--- | :--- | :--- | :--- |
| **Epistemic Governance** | 5,262 user-facing Lean 4 declarations (`4,793` theorems + `469` definitions; `5,657` gated) across all `167` modules, build-derived by [`lean/scripts/AxiomAudit.lean`](lean/scripts/AxiomAudit.lean) (earlier 3,864 / 4,077 / 4,297 / 4,382+ figures superseded; 100% imported by `lean/EML.lean`; `0` axiom violations, `sorry=0`, custom axioms `=0`; ~72% machine-generated rewrite rules) | `PROVED_LEAN4` / Automated | [TRUST_BOUNDARY.md](TRUST_BOUNDARY.md) · [ERRATA.md](ERRATA.md) · [eml/ledger.py](eml/ledger.py) · [AxiomAudit.lean](lean/scripts/AxiomAudit.lean) |
| **Discovery & Research Notes** | Complete audit of `exp11`–`exp20` (Four High-Demand Bets) & Monogate comparative study | Synthesis + Citations | [RESEARCH_AND_DISCOVERY_NOTES.md](RESEARCH_AND_DISCOVERY_NOTES.md) |
| **Exp 15–18 & 21 (Quantum & Math)** | 25 ODE/PSLQ/Lie/Bilinear laws, Shor $N=15$, `23` Arb-256b exact quantum speedups across $n=3$ (`11/11`, $1.5\times$), $n=4$ (`6/6`, up to $2.0\times$, $Q_E=2<D=4$), $n=5$ (`3`, $1.667\times$), and $n=6$ (`3`, $2.0\times$, $Q_E=3<D=6$); `0` remaining float-only `C6` classes | `CERTIFIED_ARB_256B` | [exp17_new_math_summary.json](experiments/exp17_new_math_summary.json) · [exp18_unnamed_quantum_summary.json](experiments/exp18_unnamed_quantum_summary.json) |
| **Exp 19 & 21 (Four High-Demand Bets)** | Bet 1 (`EML-4S` Cardano-closed, `EML-5S/6S` + 9-stage Order-6 `EML-O6-9S` $2.56\times$ vs Yoshida-6 at Arb $2.33\times 10^{-70}$), Bet 2 (11 certified bilinear kernels incl. `Sym_3` $27\to 18$, `Sym_4` $64\to 44$ (symmetric inputs over a commutative ring, so not comparable with Laderman's 23 or Strassen's 49 for general non-commutative products), `3x3@3x3` $27\to 23$, `Cl(3,0)` $64\to 21$, `DualQuat` $64\to 24$, `F(3,3)` $9\to 5$), Bet 3 (105q Willow surface code + DEM MC $\Lambda_{3\to 5}=4.25\times$ vs $1.06\times$ at $p=0.002$), Bet 4 (Bell SWAP Kernel `-87.5%` CNOTs + 64q E2E QSVT Attention on Willow `CosSim=0.99897`, 199 CZ) | `CERTIFIED_ARB_256B` / `VERIFIED_EXACT_CLIFFORD` | [exp21_next_plays_summary.json](experiments/exp21_next_plays_summary.json) · [exp19_all_bets_summary.json](experiments/exp19_all_bets_summary.json) · [exp19_gpu_all_bets_summary.json](experiments/exp19_gpu_all_bets_summary.json) |
| **Exp 20–21 (Monogate Inspirations & RTL)** | Khovanskii multi-point certificates (`6/6` + `EML.Khovanskii`), `F16` circuit compression (up to `-79.2%` gates + `EML.F16`), 11 C99 & Verilog-2001 RTL modules + cycle-accurate `tb_all_kernels.v` (`140,000` C99 checks via `gcc -O2 -std=c99` + live Icarus Verilog 13.0 simulation `1,400` RTL checks) | `PROVED_LEAN4` / `CERTIFIED_ARB_256B` | [exp20_monogate_inspirations.py](experiments/exp20_monogate_inspirations.py) · [generated_hw/](generated_hw/) |
| **Exp 22–24 (3D Liquid Argon MD, FG-4A, r-RESPA & MLIP Autodiff)** | C99 (`-O3 -march=native`) & PyTorch MLIP NVE benchmarks preserving liquid RDF $g(r)$ (smooth $C^4$ LJ, $N=108$). On the exp23 step-size grid, `EML-4S` **ties** Omelyan PEFRL (2,120 / 2,800 / 3,680 forces at `rel_rms_dE <= 1e-4 / 1e-5 / 1e-6`); `EML-5S` uses **17% / 5% fewer** forces at `1e-4 / 1e-5` and **9% more** at `1e-6`. The earlier "`EML-4S` saves 21.9% forces / 22.1% wall-clock vs PEFRL at `1e-5`" came from exp22's coarser step grid (2,500 vs 3,200) and is withdrawn ([ERRATA E-006](ERRATA.md)). The large savings come from published methods: Chin (1997) `FG-4A` saves **42.8% full forces (plus 800 force-gradient passes) / 36.3% wall-clock** at `1e-5` & **42.4% / 35.1%** at `1e-6`; Tuckerman-Berne-Martyna `r-RESPA-M4` saves **71.2% full forces (plus 2,440 short-range passes) / 43.1% wall-clock** at `1e-4`. On a PyTorch MLIP (`N=32`), autodiff-HVP `FG-4A` edges PEFRL in wall-clock at `1e-5` (1.40 vs 1.44 s) and `EML-5S` edges it at `1e-6` (2.68 vs 3.04 s, both 1,000 forces) | `EMPIRICAL_BENCHMARK` (C99 & PyTorch) | [exp22_liquid_argon_md.py](experiments/exp22_liquid_argon_md.py) · [exp23_argon_fg_respa.py](experiments/exp23_argon_fg_respa.py) · [exp24_mlip_fg_and_respa_fg.py](experiments/exp24_mlip_fg_and_respa_fg.py) · [Pareto Plot](docs/liquid_argon_pareto.png) |
| **Exp 25–29 (Five-Frontier Discovery Sweep, +54 Lean 4 Theorems)** | `Cl(3,1)` **256→49** (-80.86%), `Cl(1,3)` **256→56** (-78.13%), `Sym_5` **125→59** / 533 adds, `3×3` 23 mults / 84 adds; **`EML-FG6`** 6th-order force-gradient (Arb bound `1.29e-76` on the order-condition residuals at the stored coefficients); 215-digit PSLQ searches for `EML-5S`, `EML-6S` and `EML-O6-9S` (for nine of the ten `EML-O6-9S` weights no relation through degree 12 was found; their algebraic degree 39 comes from a separate exact computation); single-operator universality & quotient obstruction (26 Lean theorems); **`Ambainis NE^2`** `n=9` **`2.25×`** speedup (Ambainis 2013's own example, re-certified in Arb `1.36e-74`; 2.25× is a lower bound on the separation); Pfaffian/Khovanskii circuit lower bounds (conditional: the Lean theorem takes the zero bound `hKhov` as a premise) + GCT Koszul flattening ($\underline{W}(\mathrm{perm}_3)\ge 14$ from a finite-field rank computation, $W_{\mathbb{Q}}\le 16$; `perm_3` 7 mults, `perm_4` 20 mults, `det_3` 8 mults, `det_4` 24 mults) | **`PROVED_LEAN4`** (`3,907` decls at that release, `sorry=0`) / `CERTIFIED_ARB_256B` | [exp25](experiments/exp25_bilinear_frontier_summary.json) · [exp26](experiments/exp26_integrator_frontier_summary.json) · [exp27](experiments/exp27_single_operator_frontier_summary.json) · [exp28](experiments/exp28_super2x_quantum_speedups_summary.json) · [exp29](experiments/exp29_complexity_bounds_summary.json) |
| **Exp 30–32 (Open Conjecture Challenges, +170 Lean 4 Theorems)** | **4/3 Held–Karp sTSP** (a classical integrality-gap family — Williamson 1990, Goemans 1995, Boyd–Carr 2011 — formalized here; 86 Lean theorems: $\mathrm{HK}(G_k)=3k+3$, $\mathrm{OPT}(G_k)=4k+2$, ratio $\to 4/3$, `xGk_all_metrics_4_3`, `sep4/5` exact integral, Boyd–Carr prism tight `10/9`, 2,954-graph float-LP screen with exact rational certification of each size's best); **Dales–Żelazko / Grigorchuk $\ell^1(\mathcal{G},\omega)$** (58 Lean theorems: kills all subexponential radial weights; that exponential $\omega_c=e^{c\|g\|}$ survives the finite-codimension tests is graded analytic obstruction/reduction, and the Lean result covers the augmentation ideal); **Hardy–Littlewood 1 & 2** (26 Lean theorems: Hensley–Richards incompatibility proof, verified a 447-element admissible tuple $H_{447}$ with $447>446=\pi(3159)$ — found by the repo's own seeded search; tuples with these parameters were first given by Engelsma 2005 — Arb $\mathfrak{S}(H_{447})\approx 7.13\times 10^{339}$ with relative radius `5.52e-75`, 624.95M-pair C sieve) | **`PROVED_LEAN4`** (current build-derived count: `5,262` across `167` modules) / `CERTIFIED_ARB_256B` | [exp30](experiments/exp30_tsp_held_karp_43_summary.json) · [exp31](experiments/exp31_dales_zelazko_summary.json) · [exp32](experiments/exp32_hardy_littlewood_summary.json) |

Live interactive dashboard & REST API (`GET /api/ledger`, `POST /api/verify_inspirations`): `python -m eml.atlas_server` · License: [MIT](LICENSE) · Cite: [CITATION.cff](CITATION.cff).

<a id="experiment-1"></a>

## Experiment 1 · Representing expressions

Each expression is an ordered binary tree. The evaluator gives it a numerical
value at supplied inputs. Independently, a PyTorch leaf table supplies eight
trainable vectors, and a shared COMPOSE network combines the left and right
children into one 256-dimensional embedding. Later searches reuse the tree
syntax directly. [Tree definitions](eml/tree.py) · [Encoder](eml/compose.py) ·
[Original experiment specification](CLAUDE_EXP1.md)

The tests check numerical identities against their closed forms, output shape
and determinism, and gradient flow into the used leaf vectors and composition
weights. These checks establish that the encoder can be trained. Predictive
performance on unseen mathematics is the question reserved for Experiment 9.
[Foundation tests](tests/test_substrate.py)

<a id="experiment-2"></a>

## Experiment 2 — Enumeration & rediscovery

Run the depth-4 sweep:

```bash
python -m experiments.exp2_depth4_sweep --out /tmp/eml-depth4.json
```

Default config: `max_depth=4`, `max_internals=4`, `leaves={1, x, y}` →
3,873 enumerated trees. The evaluator excluded 279, and the rest formed 3,540
classes under probe-based clustering. [Recorded results](experiments/exp2_results.json)

The archived experiment used 14 reference functions. Running the same sweep
with the current 26-entry library reproduces the tree count, class count and
eleven matches. The expanded library reports 15 missing targets.

**Rediscovered in both runs:** `1, x, y, e,
exp(x), exp(y), exp(exp(x)), exp(x)-1, 0, ln(x), ln(y)`.

The sweep missed `−x`, `x+y` and `x·y`. Later experiments found constructions at larger operation counts.

<a id="experiment-3"></a>

## Experiment 3 — Persistent Gödel-indexed registry

Build the SQLite registry of all canonical trees:

```bash
python3 -m experiments.exp3_build_registry
```

Each canonical tree gets a deterministic Gödel integer ID
(`pair(leaf_assignment_int, shape_index)`, two-layer Catalan-product Cantor
pairing — see `eml/godel.py`). The 11 named tokens get their human names
attached; everything else is stored unnamed. Output goes to `registry.db` plus
a JSON summary.

Sample named-token IDs (stable across runs):

| name        | depth | token_id | canonical                       |
|-------------|-------|---------:|---------------------------------|
| `1`         | 0     |        0 | `1`                             |
| `x`         | 0     |        1 | `x`                             |
| `e`         | 1     |        2 | `eml(1, 1)`                     |
| `exp(x)`    | 1     |       46 | `eml(x, 1)`                     |
| `0`         | 3     |       27 | `eml(1, eml(eml(1, 1), 1))`     |
| `ln(x)`     | 3     |      111 | `eml(1, eml(eml(1, x), 1))`     |
| `exp(exp(x))` | 2   |     2213 | `eml(eml(x, 1), 1)`             |

The largest ID in this registry snapshot was 44,448,372. Experiment 5 later measured how ID size scales with tree shape. [Registry results](experiments/exp3_registry_summary.json)

<a id="experiment-4"></a>

## Experiment 4 · Growing the registry to depth six

The depth-four enumerator repeatedly evaluated the same children. The next
version stored their numerical signatures and canonical bytes so that a new
parent could reuse both. Both recorded runs capped trees at six internal nodes
and constant subtrees at depth three. This also explains why the depth-five run
found `x − 1` at depth four. Its five operations had put it beyond Experiment 2's
four-operation cap. [Enumerator](eml/enumerate_memo.py) · [Specification](CLAUDE_EXP4.md)

| Run | Classes in sweep | Newly minted tokens | Newly named construction | Enumeration time / peak memory |
|---|---:|---:|---|---|
| [Depth 5](experiments/exp4_phase5_summary.json) | 208,144 | 204,608 | `x − 1`, depth 4 | 347 s / 494 MB |
| [Depth 6](experiments/exp4_phase6_summary.json) | 261,876 | 53,732 | `ln(ln x)`, depth 6 | 1,508 s / 553 MB |

The cumulative registry held 261,880 rows after the second run, including four
earlier representatives outside this sweep. Each phase added one named token
against the original target of three. Reusing work made these runs practical,
but increasing the size cap still multiplied the number of classes. This led
to searching for a specified output in Experiment 5. [Sweep driver](experiments/exp4_depth6_sweep.py)

<a id="experiment-5"></a>

## Experiment 5 · Guided inverse search

Given a target value at several input points, the solver fixes one child of
`eml(a,b)` and works backwards for the other. With a known `a`, the implied
right child is `b = exp(exp(a) − target)`. The solver looks up its signature in
the registry and checks the assembled tree forwards. That last check matters
because exponentiation can erase a logarithm's branch difference.
[Solver](eml/inverse_search.py) · [Search design](CLAUDE_EXP5.md)

The validation target was `x − 1`. Using 152 atoms and a 261,880-entry lookup,
the solver recovered the depth-four tree in 0.20 seconds with maximum sampled
error `5.55e-16`. The batched frontier implementation also recovered it. Its
saved validation ran on CPU. The archived results establish this known-target
test. The deeper `x + 1` result came in the next experiment.
[CPU validation](experiments/exp5_gate1_output.log) · [Frontier run and device](experiments/exp5_gpu_gate1.log) · [RunPod setup](runpod/README.md)

A separate capacity test found that a balanced depth-seven tree needs a 764-bit
ID. The project added a migration to store IDs as decimal text while preserving
their exact integer values. [Capacity measurements](experiments/exp5_gate2_output.log) ·
[Registry migration](experiments/exp5_schema_migration.py)

<a id="experiment-6"></a>

## Experiment 6 · Meet-in-the-middle construction search

For each target, the search matched prospective left and right children across
the registry, then re-evaluated candidates at higher precision and classified
their domains. Round one used the registry alone. Round two added 48 gadgets,
earlier hits and substitutions to the in-memory library. The sweep covered 20
targets. The cost unit became internal operations, so a short but bushy tree
and a deep chain could be compared on equal terms. [Driver](experiments/exp6_mitm_search.py) · [Run log](experiments/exp6_mitm_output.log)

Round one found eight-operation constructions for `1/x`, `x²`, `xy` and
`x/y`. Round two found `x + 1` in 13 operations at depth eight and a
construction for `−x` in 16 operations. An eight-operation negation depended
on a branch condition. Neither round found a global square-root construction
within its library. These results gave upper bounds and candidates for Lean
certification. Experiment 7 then investigated how much smaller each could be.
[Per-target results and branch flags](experiments/exp6_mitm_summary.json)

<a id="experiment-7"></a>

## Experiment 7 — Spine search, exhaustive bounds, Lean-certified records

Experiment 7 paired upper bounds from construction searches with lower bounds
from enumerated libraries. For a full binary tree, total nodes `K = 2n + 1`
when `n` counts internal operations. The search uses three engines:

- `eml/constlib.py`: every constant tree (leaf `1` only) through 17 internals,
  deduplicated by value (31.5M values). Gives minimal sizes for constants under
  its value-dedup and precision limits (a search result, not a Lean proof).
- `eml/funclib.py`: every single-variable function through 10 internals,
  deduplicated by its signature at wide probes (22.5M classes). Together with
  meet-in-the-middle and a leaf step, this is exhaustive through 12 internals
  and gives **lower bounds**.
- `eml/spine.py`: exact inverse search down one root-to-subtree path (modes
  "need A", "need exp A", "need exp exp A", so no branch is lost below an `exp`).
  It ends in the registry, the deep constant library, half-constant lookups
  (a function child plus a constant child) and function×function lookups near
  the root. Gives **upper bounds**.
- `eml/keys.py`: dedup keys on a relative mantissa grid with splitmix64 mixing
  (see the failure modes in `FUTURE.md`).

Every hit passes the 50-digit gate (`strict_verify`) and is graded:
**global** (every variable branch cut absorbed), **principal** (the only cuts
that survive are the target's own, as for `log x`), **cut-limited**, or
**real-line** (exact for all real arguments).

```bash
python experiments/exp7_spine_search.py --compose --mitm-cmax 2   # upper bounds, ~9 min
python experiments/exp7_exhaustive_bounds.py --n 10              # lower bounds, ~45 min, ~20 GB
python experiments/exp7_constants.py --mitm                      # constants, ~20 min
python -m eml.certify_compact                                    # Lean certificates
```

**Headline: `x+1` has a Lean-proved 13-internal construction (K = 27), and the
search found no smaller tree under its recorded limits.** The 13-internal
global construction is proved in Lean (`EML.Compact.x_plus_one`, for `x ≠ 0`).
The exclusion of ≤ 12 internals is numerical, not a theorem: `funclib` prunes
trees whose intermediates reach modulus 10¹⁰, overflow `exp` or take a tiny
`Log` argument at a probe; it keeps one representative per 36-bit
relative-grid signature; and meet-in-the-middle inspects a capped number of
matches (the `x+1` row recorded 10 probe coincidences, 0 verified, 0 window
overflows). The figure is also specific to complex-global correctness with
principal `Log` and no ±∞. Odrzywołek's Table 4 lists `x+1` at K = 19
(9 internals) under the paper's conventions, which matches the real-line
figure below.

| target | best exact (internals / K) | grade | Lean theorem | lower bound (search grade, see above) |
|---|---|---|---|---|
| x − 1 | 5 / 11 | global | (Exp 4) | **5 (search)** |
| x + 1 | 13 / 27 | global | `x_plus_one` | **13 (search)** |
| −x | 16 / 33 | global | `neg_x_global` | ≥ 13 |
| 1/x | 8 / 17 | global | `reciprocal_x` | **8 (search)** |
| x² | 8 / 17 | global | `square_x` | **8 (search)** |
| exp(−x) | 9 / 19 | global | `exp_neg_x` | **9 (search)** |
| x − 2 | 10 / 21 | global | `x_minus_two_ten` | **10 (search)** |
| x + 2 | 18 / 37 | global | `x_plus_two` | ≥ 13 |
| 2x | 17 / 35 | global | `two_x` | ≥ 13 |
| x/2 | 17 / 35 | global | `half_x` | ≥ 13 |
| x³ | 12 / 25 | global | `x_cubed_twelve` | 12 ‡ (≥ 11 strictly) |
| eˣ + 1 | 10 / 21 | global | `exp_x_plus_one` | **10 (search)** |
| −ln x | 7 / 15 | principal | (`negLogTree`) | **7 (search)** |
| ln x | 23 / 47 | principal | `ln_x` | ≥ 3 † |
| ln(x + 1) | 36 / 73 | principal | `ln_x_plus_one` | ≥ 13 |
| xˣ | 32 / 65 | principal | `x_pow_x` | ≥ 12 † |
| √x | 41 / 83 | principal | `sqrt_x` | ≥ 13 |
| sinh x | 45 / 91 | global (composition) | `sinh_x` | ≥ 13 |
| cosh x | 53 / 107 | global (composition) | `cosh_x` | ≥ 13 |
| tanh x | 54 / 109 | global (composition) | `tanh_x` | — |
| x · y | 8 / 17 | global | `mul_xy` | — |
| x / y | 8 / 17 | global | `div_xy` | — |
| x + y | 37 / 75 | global | `add_xy_global` | — |

† A cut-limited tree of that size matches at every wide probe, so it hides any exact tree sharing its signature; the exhaustive bound is not informative here.

‡ One tolerance window exceeded 5M rows and was truncated, so a smaller tree cannot be fully excluded.

On the real line the picture changes. The smallest recorded constructions are
`x+y` in 9 internals (K = 19, `add_xy_real`, for `y ≠ e`), `x+1` in 9, and `−x`
in 8 (K = 17, for `x ≠ e`). Odrzywołek's Table 4 lists `−x` at
K = 15 (7 internals); an earlier version of this README misquoted 17 as the
paper's figure, and the difference is not yet reconciled.
The recorded complex-global constructions use 37, 13 and 16 respectively. Only the 13-operation result here has a matching search lower bound.

Minimal constants (search grade: exhaustive under value-dedup and precision
limits, not Lean-proved lower bounds), by exhaustive enumeration through 17 internals plus
meet-in-the-middle through 19, each re-checked at 50 digits:

| constant | minimal internals |
|---|---|
| e | 1 |
| e^e | 2 |
| e-1 | 2 |
| 0 | 3 |
| -1 | 8 |
| 2 | 9 |
| 1/e | 9 |
| e^2 | 10 |
| -i*pi | 11 |
| ln 2 | 12 |
| -ln 2 | 14 |
| -2 | 13 |
| 3 | 14 |
| 1/2 | 15 |
| -1/2 | 15 |
| sqrt e | 16 |
| 4 | 19 |
| 1/3 | ≥ 20, found 22 |
| sqrt 2 | ≥ 20 |
| i | ≥ 20, Lean 33 |
| -i | ≥ 20, Lean 29 |
| pi | ≥ 20, Lean 48 |
| i*pi | ≥ 20, found 23 |

Odrzywołek's Table 4 reports timed-out searches at K > 55 for `i`, K > 53 for
`π` and K > 47 for `√2`, i.e. at least 28, 27 and 24 internals. Those are
stronger than the ≥ 20 here (they would give `i ∈ [28, 33]`) but come from
float search, which Gate 0 showed can take the wrong branch on the negative
real axis that the `i` and `π` trees pass through. They have not been
re-checked with the branch-exact evaluator.

`i`, `−i` and `π` come from `w = L(−1) = −πi` (11 internals) and the 8-internal
division gadget: `−i = exp(w/2)` (29, `neg_i_twenty_nine`), `i = exp(w/(−2))`
(33, `i_thirty_three`), `π = w/(−i)` (48, `pi_forty_eight`). The October trees
(`EML.ComplexConstants`) used 75 and 126.

Branch exactness (Exp 8 Gate 0). Float `Log` decides the branch on the
negative real axis by rounding noise: plain cmath/numpy give `L(−1) = +πi`
where the exact value is `−πi` (and so swap `i` and `−i`). `eml/exact_eval.py`
settles it from the tree's structure; both libraries now keep *both* branches
wherever a value is not provably real, `strict_verify` rejects trees whose
branch it cannot settle, and a lower bound stops at the smallest such tree.
Rerunning both Exp 7 scripts this way (`experiments/exp8_gate0_*`) changed no
bound and no minimum, constants and functions alike; ambiguous entries are
0.14% of the constant library and 2.1% of the function library.

Several records turn out to be families, each proved in Lean for every `n`:

- `n = e − log(exp(e − n))`, with `e − n` built from `e − 1` by repeated
  `t − 1 = eml(log t, e)`: `5n − 1` internals (`natTree_spec`), minimal for 2, 3 and 4.
- `−n = exp(log(e − n)) − log(e^e)`: `5n + 3` (`negNatTree_spec`), minimal for −1 and −2.
- `x + n = x − (−n)`: `5n + 8` (`plusNatTree_spec`); `x + 1 = 13` is its first member.
- `xⁿ = exp(e − log(exp(e − n·log x)))`, with `e − n·log x` built by repeated
  `p ↦ eml(log p, x)`: `4n` (`powTree_spec`). This gives `x² = 8` and `x³ = 12`,
  the latter found only by the exhaustive search.

Caveats. Lower bounds cover trees whose intermediates stay below 1e10 in
modulus at every probe (with `exp` arguments in [−460, 700]), compared on a
~1.5e-11 relative grid. Each one also needs zero truncated lookup windows,
which every run reports. "Principal" and "real-line" are numerical grades;
the Lean theorems state each exact domain.

<a id="experiment-8"></a>

## Experiment 8 — The laws of EML (Gate 1: known-law rediscovery)

Exp 8 turns equality itself into the object of study (spec: `CLAUDE.md`).
Every tree over `{1, x}` up to `n` internals is enumerated with all members
kept (`eml/lawlib.py`). Each tree is evaluated, branch-exactly, on six
domain strata: generic complex, the strip `|Im| < π`, the right half-plane,
positive reals, negative reals, and the imaginary axis. Trees equal on a
stratum give candidate identities `member = representative`.

`eml/laws.py` judges every candidate per stratum. The filters, in order:
main probes, held-out probes, 50-digit branch-exact evaluation, then 10⁴
random points with every suspect re-checked at 50 digits. The result is a
domain profile and a label:

- **global**: holds on the generic stratum and fails nowhere;
- **off-cut**: holds generically but fails on some line;
- **strip**, **half-plane**, **real-line**.

`eml/ruler.py` keeps an identity as a rule only if equality saturation over
the rules so far cannot derive it. It uses an in-house e-graph: egglog is
not installed, and the side conditions are numeric. Every rewrite must
satisfy its rule's domain guard and be numerically true at the context
probes; that check is what blocks `exp(L 0) = 0`.

`eml/certify_laws.py` writes each rule as a Lean theorem about the literal
trees, under the guards of its domain and `Defined` for both sides. It tries
an automated proof: `Log(exp u) = u` rewrites innermost first, then
`exp_sub`/`exp_log`/`field_simp`. Proved rules go into `lean/EML/Laws.lean`,
which is now part of `lake build`; the rest are conjectures in
`laws/rules.json`.

**Gate 1 passes** (`experiments/exp8_gate1_known_laws.py`, n ≤ 6):

| Check | Result |
|---|---|
| `exp(L x) = x` | rule, global, Lean-proved |
| `L(exp x) = x` | rule, **strip only**; outside the strip it is off by `2πi·k` (unwinding numbers recorded) |
| `exp(L(exp x)) = exp x`, `exp(L 1) = 1`, `L(e) = 1` | derived from the rules |
| `x − 1`, `−Log x`, `exp x`, `negGlobalTree` | global, as in Lean |
| `L(x) = Log x` | holds everywhere **except the negative real axis** (the Gate 0 effect) |
| `negTree`, `e − x` | strip only, not global |
| 9-internal `−0.69314717623…` vs `−ln 2` | rejected by signature (2.6e-9 apart) |
| `e − e^e` vs `e^e − e` | rejected by signature |
| near-miss `1/x − 1.04e-12` vs `1/x` | passes float, rejected at 50 digits |

The October 2026 fake `1/x` was not preserved, so the near-miss is a
stand-in built the same way.

**The pipeline at n ≤ 6, one variable:**

- 20,134 trees and 860 candidates. 785 survive; 75 are rejected (42 by
  signature, 5 by held-out probes, 28 at 50 digits).
- Survivor labels: 436 global, 333 real-line, 16 strip.
- 239 basis rules, 546 identities derived within the budget (8 iterations,
  20k e-nodes, 10 s, new terms ≤ n + 1 internals), and 15 rules removed when
  minimising.
- Lean: 121 rules proved automatically, 118 conjectures.

| n | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| basis (cumulative) | 0 | 0 | 2 | 9 | 33 | 239 |
| gap (unproved basis / identities) | – | – | 0.50 | 0 | 0.075 | 0.16 |

Further checks:

- A fresh 10⁴-point search per claimed stratum found no counterexample to
  any kept rule.
- Two independent runs produced identical rules and order (same SHA-256).
- 88 trees are cut-ambiguous at the generic probes; they are counted and
  kept out of claims.

**Read these numbers with the caveats.**

- The steep basis curve is mostly an artifact of one-variable patterns.
  `eml(a, b)` depends on `a` only through `exp a`, but that is a
  two-variable law (`eml(a, b) = eml(L(exp a), b)`). Without it, every
  context `eml(·, t)` around a known identity becomes a new rule. So the
  113 "Wilkie candidates" (rules of size ≥ 5 not derivable from smaller ones
  even at 10× budget) say nothing yet about a finite basis. That question
  waits for `{1, x, y}`.
- Most conjectures are real-line rules whose proof needs `arg` and
  unwinding-number facts, which the automated cascade does not have. They
  are probe-true, not refuted.
- "Derived" means derivable within that budget, with every step checked at
  the probes. It is not a proof.

### Exp 8 over `{1, x, y}`: unwinding guards, boundary search, schemas

At n ≤ 6 over `{1, x, y}`, the first engine gave a basis of 824 rules. The
search that should have caught a false rule missed it, and Lean proved
only 157 of the 824. Three changes followed.

**1. Unwinding guards.** 645 of the 694 real-line rules differ by an exact
multiple of `2πi` at every one of 60,000 random points on all six strata.
So `exp(lhs) = exp(rhs)` holds everywhere, and the guarded rule holds
exactly where the integer defect `(lhs − rhs)/2πi` is zero
(`Identity.mod2pi`). That defect is piecewise constant. Checking a rule
instance at the probes therefore computes it exactly there, so such rules
now rewrite in any context, with no stratum guard (`ruler.select(...,
unwinding=True)`). Two related fixes:
- Instance checks now use the evaluable probes (at least 3, and at least
  half), as the identity filters already did. Before, one overflowing
  exp tower at one probe blocked every rewrite.
- Each such rule also gets a global Lean theorem
  `exp (lhs.eval env) = exp (rhs.eval env)` (`law_k_exp`). Since
  `exp(eml a b) = exp(exp a)/b`, these close by `simp`/`field_simp`: 74 of
  74 at n = 6, against 35 of 123 for the guarded statements. A false
  statement fails in the same harness (tested).

**2. Boundary counterexample search** (`eml/boundary.py`, filter 5). The
defect can only jump where a `Log` argument crosses the negative real axis.
Along 192 random lines per stratum, the search finds every such crossing,
bisects to it, and tests the identity at offsets from 1e-9 to 0.25 on both
sides. Every mismatch is re-checked at 50 digits.
- It finds the n = 6 counterexample that both 10⁴-point random searches
  missed, plus three more real-line rules that are false on the imaginary
  axis. During mining at n = 6 it demoted 14 strata that every earlier
  filter had passed.
- The soundness re-check now runs both searches with fresh seeds. A rule
  that fails is demoted to its surviving strata, and selection is redone.
  At n = 6 nothing was demoted.

**3. Schemas** (`eml/schemas.py`). With leaves `{1, x, y}`, a law in three
independent subterms appears as many two-variable specialisations.
- Anti-unification (least general generalisation of rule pairs, sharing
  variables across sides) proposes three-variable laws over `x, y, z`.
  These go through the same filter chain, now with an independent
  third probe variable.
- They join the candidates, and selection runs again.
- The smallest schema, `eml(eml(x, eml(eml(x, y), 1)), z) =
  eml(eml(1, eml(eml(1, y), 1)), z)`, is global and Lean-proved. It says
  `exp(eml(a, eml(eml(a, w), 1)))` does not depend on `a`.

**Results, n ≤ 6 over `{1, x, y}`** (`experiments/exp8_laws_n6_xy_summary.json`,
`laws/rules_n6_xy.json`, `lean/EML/Laws.lean`, `lean/EML/LawSchemas.lean`):

| | before | now |
|---|---|---|
| identities surviving the filters | 6,816 | 6,809 (7 near-zero fakes removed, see below) |
| basis (two variables) | 824 | **116** (39 global, 76 real-line, 1 strip) |
| basis with schemas | – | **66** (61 schemas, 5 two-variable rules) |
| Lean, stated identity | 157 proved / 667 conj. | 35 proved / 81 conj. |
| Lean, exp-lifted (`mod 2πi`) | – | 74 / 74 proved |
| soundness re-check counterexamples | 1 | 0 |
| Wilkie candidates (10× budget) | 150 | 29 |
| selection time | 2,375 s | 102 s (+ 573 s schemas) |

| n | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| basis, before | 0 | 0 | 1 | 9 | 57 | 824 |
| basis, unwinding guards | 0 | 0 | 1 | 7 | 17 | 116 |
| basis, with schemas | 0 | 0 | 1 | 4 | 10 | 66 |
| gap (stated) | – | – | 0.17 | 0 | 0.009 | 0.012 |
| gap (no proof even `mod 2πi`) | – | – | 0 | 0 | 0.004 | 0.003 |

One variable (Gate 1, `{1, x}`, n ≤ 6): basis 239 → 212 with unwinding
guards → **17 with schemas** (12 schemas; curve 0, 0, 2, 6, 12, 17). Gate 1
still passes. Lean on the 212: 107 proved as stated, 100/100 exp-lifted
proved; gap at n = 6 is 0.147 stated, 0.025 with no proof even `mod 2πi`;
99 Wilkie candidates (one-variable rules still cannot state the general
laws, so this number is not meaningful). `laws/rules.json` holds these
statuses; the Lean module belongs to the `{1, x, y}` run.

**What this does and does not show.**
- Most of the old basis growth was an artifact: guarded rules could not fire
  out of their stratum, and three-variable laws could not be stated. Even
  with both fixes, the basis still grows (10 → 66 from n = 5 to 6), so
  there is no plateau yet. N = 7 is the next data point.
- Every number is "within budget B": e-graph budget 8 iterations, 20k
  e-nodes, 300k rule instances, term size ≤ n + 1. All 149 saturations
  reached a fixpoint (stop = saturated), so the budget did not bind; the
  term-size cap did.
- Schemas are limited to three variables, because Lean's `Env` has three.
  They are judged by probes and Lean like any identity; 27 of 61 basis
  schemas are Lean-proved as stated, and 32 more only `mod 2πi`.
- The 29 Wilkie candidates are not derivable from smaller rules within the
  10× budget, which saturated. That is evidence, not a non-derivability
  proof. Each one is listed with its failed attempt.
- **At n ≤ 7 the budget did bind** (`experiments/exp8_laws_n7_xy_summary.json`):
  3,137,844 trees, 75,955 surviving identities, basis 1,475 (802 with
  schemas), 411 rules Lean-proved as stated and 1,064 conjectures; 782 exp-lifted
  forms are proved, 737 of them for rules not proved as stated. Of 3,269 saturations, 3,107 stopped
  on the wall-clock limit, 160 saturated and 2 hit the iteration cap. The
  n = 7 basis therefore depends on machine speed; read it as an upper bound
  on what a larger budget would keep, not as evidence about a finite basis.
  Of the 373 Wilkie candidates through n ≤ 7, 371 (including all 344 of
  size 7) had at least one rewrite blocked by the numeric context check, so they measure the guard mechanism more than
  non-derivability.
- "Wilkie candidate" is a loose name. Wilkie's identity concerns
  exponentiation on the positive integers. For exponential polynomials over
  ℂ, every true identity follows from the exponential-ring axioms together
  with the true relations among constants (van den Dries 1984; Henson–Rubel
  1984), so the analogue for `exp` alone is largely settled. These results do
  not by themselves settle the question for EML's fixed language with `Log`
  and its branch cut.

### Near-zero impostors (a filter bug, found by the novelty screen)

Seven "rules" at n = 6 said `exp(exp(u)) = 0` on the negative reals, for
`u = eml(1, eml(eml(eml(x, y), y), 1))`. exp is never 0, but there the left
side is 1e-38 to 1e-23. Every comparison was `|a − b| ≤ ε(1 + |b|)`, which
is absolute near zero, and at 50 digits ε = 1e-30. Value signatures also
merge everything below 1e-10 into the key "0".

The fix: a 50-digit match must be confirmed at 100 digits. Rounding noise
shrinks with precision; a real difference does not. `laws._mp_compare` now
counts as equal only a difference that drops by 1e20, or one that stays
below 1e-80 starting from exact 0. All results above are after the fix
(6,816 → 6,809 identities, basis 123 → 116).

<a id="flagged-probes"></a>

### Flagged probes (a second filter bug, found by the symmetry study)

Four `{1,x,i}` rules were false. One differs from its right side by exactly
`2πi` at `x = −0.37`; the other three differ by about 2.3 at `x = 0.37`. The
float evaluator had flagged exactly those probes (a `Log` argument near 0, an
overflow, or a float-ambiguous cut), and `laws.judge` skipped flagged probes
instead of checking them. The branch-exact evaluator, mpmath in both branch
modes, and Arb all agree that the sides differ. All four were Lean
conjectures, so no theorem was affected.

The fix (2026-11-24): a sixth filter, `flagged`, evaluates every flagged main
and held-out probe, and up to 8 flagged random points, branch-exactly at 50
and 100 digits. A difference fails the stratum. It runs last, so the other
filters' counts stay comparable; `tests/test_laws.py` pins the four pairs.
Reruns at n = 6 with it:

- `{1,x,y}`: unchanged. The rules file has the same SHA (`3b1d7bc…`), the
  basis is 116 (66 with schemas), and `Laws.lean` is identical.
- `{1,x,i}`: the selection pass finished, then the run was stopped during
  schema selection, which takes hours and was judged to have no gain. Results:
  - 6,713 candidates survive the filters (6,718 before);
  - sizes 3–5 are identical;
  - size 6 has 1,212 rules (1,216 before), so the basis is 1,169 (1,173 before).
  The four false rules are gone, and `tests/test_laws.py` checks this directly.

  In the re-judged rulebooks (merged from `polly/fix-laws-soundness`), `laws/rules_n6_xi.json` is re-judged
  with the fixed verifier and stamped with its version. Exactly four rules were
  refuted: the four pairs now fail on every stratum and stay in the file
  labelled `rejected`, so they are counted rather than dropped. Separately, a
  re-check that reaches no verdict now leaves its stratum unchecked rather than
  holding: 107 rules lost at least one held stratum that way (none to a
  failure), moving 6 labels from `global` to `real-line` and 3 to
  `generic-partial`. Of the 1,173 rules, 183 had every flagged point re-checked
  (`filtered`); 986 are `filtered-sampled`, meaning the flagged-point cap left
  some points unchecked or a re-check reached no verdict; and 4 are refuted.
  The same re-judge of `laws/rules_n6_xy.json` refutes nothing and changes no
  labels; 47 rules newly lost a held stratum to unchecked, and 49 now have an
  unchecked stratum in total. Exporters treat a rulebook without the current
  stamp as stale, and every consumer loads only positively graded rules. The
  four refuted rules were Lean `conjecture`s in the rulebook records, so no
  theorem depends on them. The `{1,x,i}` experiment summary and `LawsI.lean`
  are still from the earlier run.

### `i` as a token: laws over `{1, x, i}`

`i` is a **macro leaf** (`eml/macros.py`, leaf id 8). It stands for the
certified 33-node `iCompactTree` (Lean `i_thirty_three`), which Lean binds
through `iC_eval` and `iC_defined`. The Gödel number of a tree with `i` is
the Gödel number of its expansion, so token IDs stay the exact identity of
the pure-EML tree. Those numbers grow doubly exponentially with depth, so
mining sorts macro trees by bytes instead.

Results at n ≤ 6 over `{1, x, i}` (`experiments/exp8_laws_n6_xi_summary.json`,
`laws/rules_n6_xi.json`, `lean/EML/LawsI.lean`, `lean/EML/LawsISchemas.lean`):

| | `{1, x, y}` | `{1, x, i}` |
|---|---|---|
| identities surviving | 6,809 | 6,718 (3,987 global, 2,335 real-line, 351 half-plane) |
| basis curve n = 1…6 | 0, 0, 1, 7, 17, 116 | 0, 0, 4, 21, 115, **1,173** (1,169 after removing the 4 refuted rules) |
| basis with schemas | 66 | **113** (96 schemas; earlier run, not re-verified) |
| Lean, stated / exp-lifted | 35 / 74 of 74 | 412 / 583 of 584 |
| gap at n = 6 (stated / `mod 2πi`) | 0.012 / 0.003 | 0.116 / 0.029 |
| cut-ambiguous trees (generic) | – | 288 |
| Wilkie candidates | 29 | 398 |

- **Adding `i` multiplies the basis by 10 and the gap by 10.** That is the
  direction Richardson's theorem predicts once `i` (hence `π`) is cheap.
  Schemas pull most of it back (1,173 → 113 in the earlier run), so most of the growth is
  again specialisations of a few three-variable laws.
- **No trigonometry yet.** `sin`/`cos` need multiplication by `i`, which
  costs about 8 more nodes; n ≤ 6 is too small. The `i` laws are the
  cancellation laws with `a = i` and constants built from `i`.
- **New domains appear.** Half-plane rules exist only with `i`. Their exact
  domains are sectors, for example:
  `eml(i, eml(eml(i, x), 1)) = eml(1, eml(eml(1, x), 1))` holds exactly
  for `x ≠ 0` and `sin(1) − π ≤ Arg x < π`, with lower threshold about
  −2.3001. The earlier probe-based description missed both endpoint
  conventions. The lower endpoint is included and the negative real axis
  is excluded. The sector now has a Lean proof, described below. The strata
  reported only "right half-plane", a subset.
- The build: 1,096 theorems in `LawsI*`; `lake build` clean.

### Analytic sectors for the log-lift schema (2026-11-19)

For `R(a,x) = eml(a,eml(eml(a,x),1))`, write
`α = Im(exp(a))/π` and `θ = Arg(x)/π`. On `x ≠ 0`,
`R(a,x) = Log(x) + 2πik` whenever

`α − 1 − 2k ≤ θ < α + 1 − 2k`.

`eml/sectors.py` intersects those half-open windows for a shared integer `k`
to find equality sectors for `R(a,x) = R(b,x)`. Rational phase inputs keep
exact endpoints. The solver preserves isolated solutions at `Arg(x) = π`,
which can occur for negative phase shifts.

`lean/EML/Sectors.lean` proves the window-to-value step, equality under a shared
window, definedness for nonzero `x`, and the sine sector above. The driver binds
the exact Python trees to Lean by `rfl` and checks the axiom audit:

```bash
.venv/bin/python -m pytest -q tests/test_sectors.py
.venv/bin/python experiments/exp8_sector_domains.py --lean
```

The saved run has 259 numerical agreements, zero mismatches, and one explicitly
unchecked exact-cut endpoint. Lean covers the sufficient sector including its
lower endpoint. Completeness of the Python interval union is analytically
derived and tested on 15,000 rational phase combinations; it is not a Lean
`iff` theorem. This solver handles this schema, rather than arbitrary EML trees.

### Vocabulary: shared subtrees and learned macros

`eml/vocab.py`, `experiments/exp8_vocabulary.py`
(`exp8_vocabulary_summary.json`).

**Shared subtrees.** Storing each repeated exact subtree once (DAG size)
cuts the 53 certified constructions from 5,680 to 1,257 internal nodes
(22%). Examples:

| construction | tree | DAG |
|---|---|---|
| π (Lean, 48) | 48 | 28 |
| tanh | 54 | 29 |
| cosh | 53 | 33 |
| sin | 813 | 139 |
| multiplication (Oct 2026) | 2,831 | 106 |

Formula size, the measure of Exp 7, and circuit size are different
complexity measures, and they can differ by more than 25×.

**Learned macros.** The learner uses greedy compression in prefix tokens
(each node and leaf is one token). Fragments with up to three holes are
re-learned on the rewritten corpus, so macros can build on macros. It gets
no hint of the intended buttons. On the certified constructions of at most
60 nodes, it learns these, in order of selection:
`eml(a, eml(eml(1, b), 1)) = exp a + Log b − e`, `exp a − b`, `Log(e − 1)`,
**`exp a`**, **`Log a`**, **2**, **−1**, **`a − b`**, **`b / a`**, `2x`. That is
the calculator ladder the paper and the Numberphile video build by hand,
found by compression alone. On all 53 constructions the most compressive
macro is `e − a = eml(1, eml(a, 1))`, used 1,706 times; the corpus shrinks
to 8% of its tokens.
Names come from a small exp/Log normaliser. `[mod 2πi]` marks a name that
used `Log(exp u) = u`, which holds exactly only on the strip.

### Cross-reference with Fungrim

`eml/crossref.py`, `experiments/exp8_crossref.py`
(`exp8_crossref_summary.json`). Source: Fungrim, the Mathematical Functions
Grimoire, at commit b7c3ca6e. It is parsed with `ast`, never executed. The
topics used are exp, log, sine, sqrt, powers, atan, π and the imaginary
unit.

- **Audit.** Of 411 entries, 330 are equalities. 152 of those can be
  evaluated (elementary heads, supported assumptions), and **all 152 hold**
  at 300 points each, half of them edge points next to cuts. Mismatches at
  30 digits are re-checked at 80. No entry fails. That is the expected
  answer for a curated table, and now it is measured.
- **EML sizes.** 122 identities translate (through certified gadgets).
  Median size of the larger side: 447 internal nodes, DAG 113. The largest
  is a Machin-type π formula of 1.69M nodes, DAG 442k. Only two Fungrim
  identities fit the laws range (≤ 7 nodes), `exp 0 = 1` and `exp 1 = e`,
  and both are derivable from our `{1,x,y}` and `{1,x,i}` rulebooks. Six
  translations are rejected; these are artifacts where a gadget's own
  excluded point (Log gadget at 1) is hit by a constant.
- **Novelty screen of our rules.** 113 of 116 `{1,x,y}` rules, 1,167 of
  1,173 `{1,x,i}` rules and 156 of 157 schemas follow from
  `exp(Log u) = u` and `Log(exp u) = u (mod 2πi)` alone. Their content is
  their exact domain, i.e. where the unwinding terms vanish. The remaining
  10 need a common factor pulled out of a `Log` or `exp(0) = 1`, which the
  screen does not apply. So we found **no identity that is new modulo
  2πi**. What is new is the domains, and the counts.
- **The Riemann hypothesis.** Fungrim has 11 statements equivalent to RH.
  Every one needs a construct no finite EML tree has: ζ or its zeros,
  `π(x)` with `li`, `σ(n)` with `H_n` (Lagarias), Robin's `σ(n)` with
  `γ`, Keiper–Li λ, de Bruijn–Newman Λ, or Landau's `g`. Finite trees can
  evaluate each instance (one `n`), not the quantifier over all `n`.
  Reaching RH needs new operators (Σ, limits), i.e. a different language.

### Families: fixed points, family laws, and RH as EML trees

**Fixed-point constants** (`experiments/exp8_fixed_constants.py`). The
exhaustive branch-exact library through 17 internals plus one
meet-in-the-middle level covers every tree with ≤ 19 internals, with no
window overflow and no branch ambiguity. Results:
- **No EML tree with ≤ 19 internals equals Ω = W(1)** (the fixed point of
  t = e^(−t)), γ, ζ(3) or Catalan's G.
- The control ln 2 is found at 12.
- The golden ratio, certainly an EML number (√5 is elementary), is also
  absent, so "≥ 20" says nothing about whether Ω is elementary. That stays
  open; as a *function*, Lambert W is provably not elementary (Bronstein,
  Corless, Davenport & Jeffrey 2008).

**Why fix, iter and Σ are new operators.**
- Finite sums and iterations are ordinary (bigger) trees.
- Sums over a variable or infinite range are not. Every EML tree is
  differentially algebraic (exp, log and subtraction are, and composition
  preserves it); ζ and Γ are not (Hölder; Hilbert–Ostrowski). So no tree
  equals ζ on any open set.
- What indexing adds is a **family**: a program n ↦ T_n. That is enough to
  *state* Π₁ conjectures about trees.

**The family layer** (`eml/family.py`). Expressions with index variables
compile to EML trees through certified gadgets. The generator only loops
and forms integers from indices; all analysis stays inside the trees.
`eml_value` evaluates the shared tree directly, so tree and expression can
be compared.

**Family laws** (`eml/family_laws.py`, `experiments/exp8_family_laws.py`,
`lean/EML/FamilyLaws.lean`). The search covers Σ_{k=1}^n f(k) = F(n) and
the same with Π: bodies with ≤ 3 operations and closed forms with ≤ 4, over
+ − × ÷ exp log. Results:
- 591 matches, 590 verified at 50 digits for n ≤ 60. 115 have a body that
  depends on k.
- **112 of 115 are Lean-proved by induction.** Unproved: the product
  Π k/(1+k), the sum Σ log(k/(1+k)), and Σ k·log 4.
- Examples: Σ log(1 + 1/k) = log(n + 1) (telescoping),
  Σ 1/(k + k²) = n/(n + 1), Π (1 + 1/k) = n + 1, Π e^k = e^(n(n+1)/2).
- Compiled to EML, both sides agree for n = 1…6 in 93 laws. In 22, an
  intermediate is exactly 0 (k − 1 at k = 1), where the addition and
  division gadgets are undefined.
- **Closed-form gap:** 95.7% of the 2,287 k-dependent bodies have no sum
  closed form within the budget (99.3% for products). Some need a larger
  budget (Σ k²). Some have no elementary closed form at all (Σ 1/k).

**RH and the Lagarias program.** Lagarias proved that RH is equivalent to
σ(n) ≤ H_n + exp(H_n)·log(H_n) for every n ≥ 1. In
`lean/EML/Programs.lean`, `lagarias_program` proves that the EML program
is defined and computes the difference between the two sides (right minus left)
for every positive n. The theorem `rh_program_iff` identifies nonnegativity
of this output for all n with Mathlib’s divisor sum and harmonic number
inequality. Lagarias’s equivalence with RH is a literature result here.

[RHLagariasBounds.lean](lean/EML/RHLagariasBounds.lean) gives a sufficient
test using only n, its divisor sum and Euler’s constant γ. Set
A = log(n) + γ. For n ≥ 2 the program output is strictly positive whenever
σ(n) ≤ A + exp(γ) n log(A). In particular, σ(n) ≤ 3n suffices for n ≥ 1024.
More generally, for any fixed divisor-sum ratio bound C, strict positivity
holds when n ≥ 2 and n ≥ exp(exp(C/exp(γ)) − γ). The record transfer theorem
can certify an interval by checking its successive record ratios; run
`.venv/bin/python -m experiments.rh_divisor_filter --record-start 7124`
for the interval ending at one million.

These bounds follow from the classical lower estimate A < H_n. To reproduce the
finite interval-arithmetic check, run
`.venv/bin/python -m experiments.rh_divisor_filter`.

The earlier complex roots-of-unity construction in `eml/rh.py` and
`lean/EML/RH.lean` has a domain failure. At n=3, d=2, the summand
1+exp(−3πi) is exactly zero. The compact addition circuit takes its
logarithm. `lean/EML/RHDomainCheck.lean` proves the gap circuit is undefined
at n=3 and refutes the assertion `RH_EML` for that particular encoding.
Agreement to 40 numerical digits can hide the singularity.

<a id="fixed-point-searches"></a>

### Fixed-point searches with a repeated subtree

The finite-tree search put Ω beyond 19 internal operations within its bounds.
The next experiment changed the representation. A tree `F(x)` specifies one
step, and its output can be fed back as the next input. The sweep found
fixed-point trees for Ω in nine operations, ln 2 in six and 1/2 in nine. The
root-finder search then found the golden ratio and √2 at fixed-point size 19.
For π it found no match through size 21 within the tested root-finder shape
and size-eight library. Lean proves the fixed-point equations. Convergence
from the chosen seed was tested numerically. [Iteration sweep](experiments/exp8_rational_trees_summary.json) ·
[Root-finder results](experiments/exp8_root_fix_summary.json) · [Lean theorems](lean/EML/Rational.lean)

<a id="operator-ladder"></a>

## The operator ladder: from + to the Fourier transform (2026-11-19)

The ladder constructs selected arithmetic and analytic operators as trees over
`{1, x, y}`, rung by rung, each with a Lean theorem `Defined ∧ eval = target`
on a stated domain (`lean/EML/Ladder.lean`, `LadderGamma.lean`,
`LadderFourier.lean`; Python mirrors in `eml/ladder.py`). The driver
`experiments/ladder_operators.py` binds all 39 Python trees to their Lean
definitions by `rfl` (one generated file) and checks each at 40 random domain
points at 50 digits with the branch-exact evaluator
(`ladder_operators_summary.json`, `ladder_operators_output.log`). Result: 39/39
bound, every max relative error ≤ 2e-49.

| rung | operator | tree | DAG | domain (Lean) |
|---|---|---|---|---|
| 1 | x + y, x − y | 23 each | 15 | **every** real x, y (`add_xy_total`, `sub_xy_total`) |
| 1 | x + y (compact) / x − y (compact) | 9 / 5 | | real, y ≠ e / complex x ≠ 0, Im y ∈ (−π, π] |
| 2 | −x, x·y, x/y, 1/x | 16, 8, 8, 8 | | complex, off 0 and e^e (`EML.Compact`) |
| 3 | exp, ln, x², √x | 1, 23, 8, 41 | | complex, off finitely many points |
| 3 | xʸ, x^(1/y), log_y x, \|x\| | 12, 12, 14, 29 | | x off (−∞, 0], x ≠ 1, y ≠ 0, e^e; \|x\| real x ∉ {0, ±1, e^e} |
| 4 | sin, cos, tan, cot, sec, csc | 164, 135, 173, 307, 143, 172 | 57–81 | **complex** z off a discrete set (zeros, poles, gadget points) |
| 4 | sinh, cosh, tanh | 45, 53, 54 | | complex (`EML.Compact`) |
| 5 | arctan, arcsin, arccos, arsinh | 169, 289, 377, 68 | 51–130 | real (arctan x ≠ 0; arcsin/arccos 0 < \|x\| < 1; arsinh x ≠ 0, e^e), equal to Mathlib's `Real.*` |
| 6 | fract x, ⌊x⌋ | 244, 267 | 108, 115 | **every** real x |
| 7 | Γ(s), m! | family `gammaSeqTree n`: 93, 149, 280, 806 (n = 2…5) | | limit n → ∞, `s ∉ −ℕ` and a countable guard set |
| 8 | DFT on ℤ/2, Fourier integral | 23 + 23; Gaussian 73 | | DFT: every real pair (= `ZMod.dft`); `𝓕[e^{−πx²}] = e^{−πξ²}` with Mathlib's `Real.fourierIntegral` |

How each rung works:
- **Rung 1, no excluded points.** The compact gadgets exclude points
  because some logarithm sees `e − y` or `x`, which vanish on the real line.
  `liftTree` (7 nodes, `C = e − log(e^e − log(e − e^e))`) has `K = e^C` with
  `0 < Im K < π` (proved from `e^e < 21`, `π > 3`). Then `K − b` never
  vanishes for real `b`, and `log exp(K − a − b)` is exact, so
  `a + b = eml(C, exp(eml(log(eml(C, exp b)), exp a)))` and
  `a − b = eml(log(eml(C, exp b)), exp(eml(C, exp a)))` hold for all reals.
  The constant was found by scanning the exhaustive constant library for the
  smallest `C` with `e^C` off the real axis.
- **Guards are always "≠ e^e".** Every compact gadget's side condition
  `exp 1 − log w ≠ 0` is equivalent to `w ≠ e^e` (`guard_of_ne`), which is
  how the domains in the table are stated.
- **Rung 4.** `cos z = cosh(iz)`, `sin z = −i·sinh(iz)`, `tan z =
  −i·tanh(iz)` reuse the certified hyperbolic gadgets on `iz = i·z` (`i` is
  the 33-node tree). The earlier `EulerTrig` sine and cosine covered only
  `[0, 1]`; these cover the complex plane minus a discrete set.
- **Rung 5.** `arctan z = −i/2 · log((1 + iz)/(1 − iz))` is literally
  Mathlib's `Complex.arctan`; `arcsin x = arctan(x/√(1 − x²))`,
  `arccos = π/2 − arcsin` (with the rung-1 total subtraction),
  `arsinh x = log(x + √(1 + x²))`.
- **Rung 6: the branch cut is a floor function.** `Im Log(e^{iθ})` is `θ`
  reduced into `(−π, π]`, a sawtooth (Mathlib: `arg_exp_mul_I`, `toIocMod`).
  With `z = −e^{−2πix}`, `Log z = i(π − 2π·fract x)`, and
  `fract x = A − (i/2π)(e − Log z)` with `A = 1/2 + ie/2π`; `⌊x⌋ = x − fract x`.
  The lift constant keeps every logarithm argument off zero, so both hold for
  every real `x`, including the integers (where the float evaluator cannot
  choose the branch, but Lean can). That `arg` is a sawtooth is classical; the
  point here is that the language already contains floor, so the integer
  functions built from `+, −, ×, ⌊/⌋, ^` (Mazzanti's arithmetic terms, which
  include `n!` and much of number theory) are EML-expressible too.
- **Rung 7: factorial.** `Γ` is not elementary (Hölder), so no finite tree
  equals `x!` on an interval. `gammaSeqTree t n` evaluates to Mathlib's
  `Complex.GammaSeq s n = n^s n!/(s(s+1)⋯(s+n))` exactly
  (`gammaSeq_spec`), so the family converges to `Γ(s)` (`gamma_limit`, via
  `GammaSeq_tendsto_Gamma`), and at `s = m + 1` to `m!` (`factorial_limit`).
  This construction uses `natTree n!` for its factorial constant. A shorter
  product would need to avoid the exceptional value `e^e`. The later
  theorem `ee_bounds` puts it strictly between 15 and 16.
- **Rung 8: Fourier.** The transform maps functions to functions, so it is
  not one tree. On `ℤ/2` the DFT of `(x, y)` is `(x + y, x − y)`, exactly the
  rung-1 trees (`dft_two`, against `ZMod.dft`). On `ℝ`, the tree
  `G(x) = 1/exp(π·x²)` satisfies `Real.fourierIntegral G ξ = G(ξ)`
  (`gauss_fourier_fixed`); `G` is undefined on a finite set, which the
  integral ignores. A general tree-to-tree transform cannot exist (the
  transform of an elementary function is usually not elementary, and
  equality is undecidable); certified transform pairs are what EML can hold.

Caveats: domains outside rungs 1, 6 and 8 (DFT) still exclude isolated
points, mostly because the multiplication gadget takes `log` of both factors.
The lift trick removes them (it is how rungs 1 and 6 reach every real), at a
cost in size. Sizes are upper bounds from composition, not minima.

<a id="dictionary"></a>

## A math dictionary as EML circuits (2026-11-19)

Fungrim (Johansson's Mathematical Functions Grimoire, commit `b7c3ca6`, all
61 topics, 2,762 entries, 2,230 equalities; parsed with `ast`, never
executed) compiled to circuits of `eml` gates (`eml/dictionary.py`,
`experiments/dictionary_circuits.py`, `dictionary_circuits_summary.json`,
~2 min). A circuit's size is its DAG size: every distinct subtree is one gate,
wired wherever it is used.

How the smallest circuit is chosen:
- Every side of an identity is compiled with the certified gadgets and the
  operator ladder. Most operations have several gadgets with different sizes
  and domains: addition is 9 gates on the reals (except `y = e`), 13 on a
  strip, 23 on all reals, 37 on the complex plane; the logarithm is 3 gates
  off the negative axis or 23 on the whole principal branch; `sin` is the
  ladder tree or Euler's formula; integers are unary (`5k − 1`) or binary
  (doubling and adding one, `O(log k)`).
- The search orders the variant choices by circuit size and keeps the first
  that evaluates correctly (branch-exact, 30 digits) at points drawn from the
  entry's own assumptions. A circuit that is never wrong but is undefined at
  some sample points (a gadget's excluded 0) is graded "off isolated points".
- An identity gives two expressions for one quantity, so the smallest
  circuit for the entry is the smaller valid side. This is what "using the
  dictionary" buys: in 529 entries one side has no finite circuit (an
  infinite sum, an integral, Γ, a special function) and the other does.

Results:
- **678 entries compile** (652 exact on every sample point, 26 off isolated
  points); 545 need a limit (an infinite sum in 222, an integral in 121, Γ in 111, a factorial in 75, …);
  983 use constructs outside EML's reach (θ-functions, sets, `Re`/`Im`,
  more than three variables). Of the 330 equalities in the eight elementary
  topics, 252 compile (the Exp 8 translator managed 122).
- Circuit sizes: median 29 gates, 90% ≤ 90, largest 171. As trees the same
  circuits total 67,609 nodes; as separate circuits 27,910 gates; **as one shared
  circuit for the whole dictionary, 5,014 gates.**
- The gadget a circuit wants depends on the domain: the 3-gate logarithm wins
  143 times, the real 9-gate addition 61, the ladder trigonometry 82; the
  complex-safe versions win only where the domain needs them.
- Examples, as smallest circuits: the Bell generating function
  `Σ B_n xⁿ/n! = exp(eˣ − 1)` (7 gates; exhaustive minimum 3), the Bernoulli
  generating function `z/(eᶻ − 1)` (14), the Fibonacci generating function
  `z/(1 − z − z²)` (25), `Σ_k C(n, k) = 2ⁿ` (20), `Γ(z+1)/Γ(z) = z` (0).

**Exact minima** (`experiments/dictionary_minimal.py`,
`dictionary_minimal_summary.json`). For the 270 one-variable entries defined
on the eight complex probes, the exhaustive one-variable library through 9
internals (3.57M functions) gives the exact minimum tree for 74, and shows
that the other 196 need more than 9 internals. Where both are known, the
gadget circuit is already minimal except in two entries: `exp(eˣ − 1)` is
`eml(eml(x, e), 1)` (3 gates, not 7), and `log(1/q)` takes 7, not 11. These
minima are for the function on the complex probes; a circuit valid only on
the reals can be smaller.

<a id="hardware"></a>

## The eml gate in hardware (2026-11-19)

`hardware/eml_gate.py` (Amaranth HDL) is a sequential circuit for
`out = exp(a) − ln(b)` in `W`-bit fixed point (`F` fraction bits, 4 guard
bits). Both halves use multiplicative normalisation with **one shared
datapath**: a barrel shifter (`x >> k`), an adder (`x + (x >> k)`), an
adder/subtractor for `z`, and a table of `ln(1 + 2^−k)`. exp reduces `a` into
`[0, ln 2)`, multiplies `x` by factors `1 + 2^−k` while subtracting their
logs, and applies the power of two last; ln normalises `b` into `[1, 2)` and
grows `x` toward 2, accumulating `−ln b` directly onto `e^a`, so the final
subtraction costs nothing. No multiplier.

`experiments/hw_eml_gate.py` simulates it cycle-accurately (60 random inputs
per width, compared with `exp(a) − ln(b)` at the rounded inputs) and
synthesises it with yosys to two-input gates (`abc -g`):

| width | two-input gates | flip-flops | cycles (mean / max) | max error |
|---|---|---|---|---|
| 16 bits (F = 10) | 1,044 | 58 | 52 / 59 | 0.8 ulp |
| 24 bits (F = 16) | 1,448 | 75 | 74 / 87 | 0.7 ulp |
| 32 bits (F = 22) | 1,753 | 91 | 95 / 113 | 0.5 ulp |

The **complex gate** (`ComplexEmlGate`: principal `Log`, `arg ∈ (−π, π]`)
adds the circular shift-add mode of Walther's unified CORDIC: a second
barrel shifter, a `y`-adder and a table of `atan(2^−k)`. `e^ar / Kc` comes
from the exp steps (started at `ar − ln Kc`, so the rotation gain cancels
with no multiplier), a rotation by `ai` gives `e^ar(cos ai + i sin ai)`, and
vectoring `(br, bi)` gives `Kc|b|` and `arg b` (left half-plane pre-rotated
by `±π/2`, so `arg = π` on the negative axis). Tested on random inputs with
every tenth `b` on the negative real axis:

| width | two-input gates | flip-flops | cycles (mean / max) | max error |
|---|---|---|---|---|
| 16 bits | 2,536 | 125 | 91 / 100 | 1.5 ulp |
| 24 bits | 3,466 | 166 | 122 / 133 | 1.8 ulp |
| 32 bits | 4,266 | 206 | 153 / 167 | 1.9 ulp |

At 32 bits one real `eml` gate is about 1,750 gates plus 91 flip-flops, and
the complex one 4,270 plus 206; both are smaller than a 32-bit array
multiplier. With the constant `1` it generates every
elementary function, so a tree or DAG from the dictionary runs on this one
unit, one gate evaluation per ~100 cycles; a circuit of `g` gates costs `g`
evaluations, or `g` copies in parallel. Not yet done: a bit-serial version
(smaller area, more cycles), floating point, and a lower bound on the size.

Tools: `amaranth` and `yowasp-yosys` are not in the project venv; the
experiment's docstring says how to install them in a separate venv.

**Self-similarity: where Γ cancels.** `Γ` is not elementary, but the
reflection formula `Γ(z)Γ(1 − z) = π/sin(πz)` makes
`1/(Γ(z)Γ(1 − z)) = sin(πz)/π` a finite EML circuit, proved in Lean
(`EML.LadderGamma.invRefl_spec`, against Mathlib's `Gamma_mul_Gamma_one_sub`).

**Γ as a finite recurrent circuit.** No finite *acyclic* tree equals `Γ` on
an interval: every EML tree satisfies an algebraic differential equation and
`Γ` satisfies none (Hölder 1887). The self-similarity `Γ(s + 1) = sΓ(s)`
gives the next best thing: one finite tree `gammaStepTree` in `(s, n, P)`,

  `P ↦ P · ((n+1)/n)^s / (1 + s/(n+1))`,

whose orbit from `P₁ = 1/(s(s+1))` is exactly Euler's product and converges
to `Γ(s)` (`gamma_recurrent`, Lean; `e^e ∈ (15, 16)` is proved on the way, so
no integer `n` hits a gadget guard). A finite tree with a back-edge is a
register loop in hardware: Γ costs time, not area. The sine connection:
`sin(πz)/π = z ∏(1 − z²/n²)` has a zero at every integer, and
`1/Γ(z) = z e^{γz} ∏(1 + z/n) e^{−z/n}` keeps only the non-positive ones;
`1/(Γ(z)Γ(1 − z))` puts the two halves back together, which is why that
product is elementary and Γ alone is not. Euler's product converges like
`1/n` (1.1% at n = 400 for s = 2.5); choosing a faster-converging recurrence
(Stirling, Lanczos) is the selection step still to do.

<a id="quantum"></a>

## Reversible real EML oracle (2026-11-19, certified 2026-11-23)

`quantum/eml_reversible.py` builds an X/CNOT/Toffoli circuit for a finite-precision
real approximation of `exp(a) − ln(b)`. It computes the result, XORs it into an
output register, then reverses the computation to clear the workspace. Inputs
are retained. `encode_inputs` checks the quantized nominal input domain: `b > 0`
and `exp(a)` within the positive input range. The result register is widened and
retains guard bits.

The continuation fixed a signed-comparison overflow bug and a range-reduction
schedule that did not cover the most negative supported inputs. Tests exhaust
small adders, subtractors and signed comparators, and check workspace cleanup,
arbitrary output-register contents, oracle involution and numerical accuracy.

```bash
.venv/bin/python -m pytest -q tests/test_quantum.py
.venv/bin/python experiments/quantum_eml_gate.py
```

**Certified sweep (2026-11-23).** Each output is compared with an Arb ball
for `exp(a) − ln(b)` at the rounded inputs, so every error below is an interval
in nominal ulp (`2^-F`), not a float estimate. At `W = 10` every valid input
pair is simulated (307,111 of them); at 16 and 24 bits, 65,536 random inputs
plus the edges of the domain. The simulator is bit-sliced: one Python integer
per qubit, bit `j` belonging to sample `j`, so a Toffoli is one `&` and `^` over
all samples. A full configuration takes about a second.

Qubits are given for three workspace policies: none reused, reuse after each
adder, and also uncomputing comparison differences and the `ln` loop's
temporaries (level 2, the default). Toffolis are compute + copy + uncompute,
level 0 / level 2.

| W / F | G | worst error (ulp, certified) | rms | ≤ ½ ulp | qubits, level 0 → 2 | Toffolis, level 0 / 2 |
|---|---|---|---|---|---|---|
| 10 / 5 (all inputs) | 4 | 1.803 | 0.190 | 96.85% | 5,828 → 1,629 | 18,716 / 23,816 |
| 10 / 5 (all inputs) | 8 | 0.110 | 0.013 | 100.00% | 9,384 → 2,433 | 30,188 / 38,840 |
| 16 / 10 | 4 | 9.587 | 0.764 | 94.58% | 12,138 → 3,375 | 39,778 / 50,082 |
| 16 / 10 | 8 | 0.315 | 0.020 | 100.00% | 17,054 → 4,499 | 55,778 / 70,898 |
| 16 / 10 | 10 | 0.074 | 0.005 | 100.00% | 19,824 → 5,121 | 64,786 / 82,650 |
| 24 / 16 | 8 | 2.743 | 0.102 | 99.17% | 37,914 → 11,979 | 130,270 / 156,310 |
| 24 / 16 | 10 | 0.721 | 0.032 | 99.93% | 41,996 → 13,025 | 143,934 / 173,534 |

The exhaustive 10-bit run is the first uniform accuracy statement for this
oracle: with eight guard bits it is within 0.11 ulp on every input. The 24-bit
worst case (2.74 ulp at G = 8) was hidden by the old 36-sample check, which
reported 0.859. Two guard bits more bring it to 0.72. Reusing workspace cuts
qubits by a factor of 3.1 at 24 bits, for 20% more Toffolis. All runs preserved
inputs and returned every workspace qubit to 0. These are basis-state
simulations of reversible classical arithmetic; they say nothing about quantum
hardware performance or a speedup. Results are in
`experiments/quantum_eml_gate_summary.json`.

<a id="transformer"></a>

## Transformer math as EML circuits (2026-11-19)

`eml/transformer.py` builds every operation of a transformer block from the
certified gadgets, over input leaves for activations and weights alike:
matrix–vector products (sums of products), softmax (exp, sum, divide), layer
norm (mean, variance, `√`, ε = 10⁻⁵), single-head attention (scaled dot
products, softmax, weighted sums, output projection), and **GELU in its tanh
form** `x/2 · (1 + tanh(√(2/π)(x + 0.044715x³)))`, compiled as
`x / (1 + e^{−2√(2/π)(x + 0.044715x³)})`.

The default `Ops()` now uses total real addition, subtraction and multiplication,
division with a positive denominator, and square root of a positive value.
These primitives have Lean contracts bound to the Python trees. The total GELU
theorem `EML.Transformer.geluTotal_spec` includes `x = 0` and removes the old
gadget exclusions, assuming defined constant trees with the stated values for
`−2√(2/π)` and `0.044715`. The earlier guarded recipe and `gelu_spec` remain
available through `Ops(arithmetic="compact")`.

`experiments/transformer_circuits.py` builds each piece as one shared DAG
(`eml.circuit.Circuit`), compiles it once, and evaluates five deterministic
random trials as Arb balls (python-flint), doubling the precision until the
radius is below 10⁻⁴⁰. Constant subtrees are evaluated once in Arb and audited
against the branch-exact evaluator. Each output is compared with a plain
float64 implementation. The whole run takes 48 s (it took about eight minutes
with mpmath).

| circuit | inputs | Compact gates | Total gates | Max error vs float64 | Certified radius, total | Arb bits, total | `Log` sites on the cut, compact / total |
|---|---|---|---|---|---|---|---|
| GELU (tanh form) | 1 | 272 | 769 | 1.8e-16 | 4.2e-41 | 372 | 8 / 0 |
| softmax, n = 4 | 4 | 57 | 165 | 1.1e-16 | 2.6e-50 | 186 | 0 / 0 |
| layer norm, n = 4 | 12 | 354 | 1,079 | 2.4e-16 | 1.9e-94 | 372 | 28 / 0 |
| attention, seq 3, d 2 | 22 | 1,040 | 5,925 | 1.1e-16 | 9.3e-95 | 372 | 188 / 0 |
| transformer block, seq 2, d 2, d_ff 4 | 44 | 1,967 | 10,613 | 3.3e-16 | 6.3e-44 | 372 | 312 / 0 |

The last column counts input-dependent `Log` sites whose argument ball touches
the negative real axis. Total arithmetic has none, so its outputs do not depend
on a branch choice at these inputs; compact arithmetic relies on the principal
branch at up to 312 sites in the block.

Notes:
- The errors use `|actual − reference| / max(1, |reference|)`. These are sampled
  comparisons, not a rounding-error bound or a theorem for the whole block.
- The total block costs about 5.4 times the compact block. The compact mode
  retains isolated exclusions at zero and `e^e` in multiplication/division.
- Compact GELU's 272 gates are mostly its constants (π, and 0.044715 = 8943/200000
  as binary integer circuits). A weight-style constant input would cost 0.
- Tests cover exact-zero GELU, old excluded points, constant layer norm, and
  near-constant layer norm. The driver also checks a block with 44 activation
  and weight input leaves at zero, with unit normalization scales; its largest
  output residual is 2.8e-61 at 60 digits.
- Constant evaluation now follows the shared DAG without expanding repeated
  subtrees. Layer norm divides by its standard deviation before scaling by
  gamma, avoiding a large reciprocal inside the product recipe.
- The estimated serial costs are 300,951 cycles for the compact block and
  1,623,789 for the total block at 153 cycles per complex gate. This assumes
  representable intermediates. It is not a fixed-point block simulation;
  exponential constructions can need more precision and range.

```bash
.venv/bin/python -m pytest -q tests/test_transformer.py
.venv/bin/python experiments/transformer_circuits.py
```

The summary records primitive/tree bindings, the zero-block check, and the
numerical experiment separately. The GELU constant contract remains parametric;
there is no single formal theorem for the complete transformer block.

<a id="circuits"></a>

## Circuits and ball arithmetic (2026-11-23)

`eml/circuit.py` stores trees as one hash-consed DAG in flat integer arrays:
`left[i]`, `right[i]` per node, leaves encoded as negative ids, nodes in
topological order, and one unique table so that equal subtrees get the same id
on first sight. A tree's written size can be exponential in its gate count; the
circuit never expands it.

`Circuit.evaluate_ball` evaluates every node as an Arb ball (python-flint 0.9),
a rigorous enclosure of the exact value. `Log` at a ball that touches the
negative real axis is a *cut site*. Such a site is harmless when it sits inside
`exp(L z)` (the log template, whose output is used only under `exp`), because
there `exp(L z) = z` on every branch; `cut_sites_safe` checks this structurally,
and the experiments also re-evaluate with the branch flipped. Everything new
since 2026-11-23 uses this evaluator.

**Ramanujan's 1/π series** (`experiments/ramanujan_pi.py`), partial sums of
`1/π = (2√2/9801) Σ (4k)!(1103 + 26390k) / ((k!)⁴ 396^{4k})`, built two ways:
from the generic dictionary compiler, and structurally (factorial chains and
powers of 396 shared across terms).

| terms K | way | written tree (internal nodes) | DAG gates | depth | certified digits of π | ball evaluation |
|---|---|---|---|---|---|---|
| 1 | structural | 584 | 162 | 88 | 7.1 | 2.4 ms |
| 2 | structural | 1,980 | 357 | 138 | 15.2 | 5.2 ms |
| 30 | structural | 626,498 | 3,335 | 954 | 239.2 | 47 ms |
| 30 | compiler | 638,613 | 135,333 | 5,504 | 239.2 | 1.67 s |

Every ball contains the exact rational partial sum, and every cut site is inside
an `exp(L z)`. The digits are certified for the *partial sum*; that the sums
tend to π is Ramanujan's theorem (proved by the Borweins, 1987), not formalised
here. The branch-exact evaluator overflows from K = 2 on; on the 135,333-gate
circuit Arb is 10× faster than mpmath at the same precision
(`experiments/circuit_benchmark_summary.json`). The explorer
(`docs/ramanujan_explorer.html`) shows both circuits and the transformer
pieces as labelled, traversable trees.

<a id="lie"></a>

## Primal and dual: derivatives on circuits, Lie algebras from Lie groups (2026-11-23)

`eml/dual.py` differentiates any circuit. One gate has
`d eml(a, b) = exp(a) da − db / b`, and this derivative does not depend on the
branch of `Log`. So a forward pass carries (value, tangent) pairs (dual numbers),
and a reverse pass carries adjoints; both run in Arb. `derivative_tree` also
builds `d/dx` as a new EML tree.

| check | result |
|---|---|
| GELU′, forward and reverse vs the analytic derivative | 4e-57 (compact), 1e-26 (total) |
| d/dx GELU as an EML tree (571 gates from 272) vs forward pass | 1e-56 |
| softmax Jacobian (n = 4) vs analytic | 5e-52 |
| 10,613-gate block, 44 inputs: `wᵀ(J v) = (Jᵀ w)ᵀ v` | 4e-24; 0.16 s per pass |

`eml/lie.py` takes the group as the primal object and its Lie algebra as the
dual one. Each one-parameter subgroup `exp(i t λ_k)` of SU(n) (generalized
Gell-Mann `λ_k`) is a matrix of EML trees in `t`. A dual-number pass at `t0`
gives `U` and `U′`, hence the generator `X = U†U′`. The bracket comes from the
derivative of the adjoint action, and the structure constants from
`f_abc = −(i/4) tr([λ_a, λ_b] λ_c)`.

| group | generators | gates | `U` vs Arb `expm` | generators recovered | `f_abc` (nonzero) | random element: unitarity, `det = 1` |
|---|---|---|---|---|---|---|
| SU(2) | 3 | 218 | 1.5e-56 | 4.4e-55 | 2.5e-54 (3) | 2.9e-55, 2.9e-55 |
| SU(3) | 8 | 626 | 1.5e-56 | 4.4e-55 | 2.5e-54 (27) | 1.1e-54, 1.6e-54 |
| SU(4) | 15 | 1,202 | 1.5e-56 | 4.4e-55 | 2.5e-54 (87) | 2.9e-54, 5.3e-53 |
| SU(5) | 24 | 1,943 | 1.5e-56 | 4.4e-55 | 2.5e-54 (198) | 7.4e-54, 1.1e-52 |
| SU(6) | 35 | 2,853 | 1.5e-56 | 4.4e-55 | 2.5e-54 (375) | 1.6e-53, 6.1e-52 |

SO(2) is an 80-gate circuit. SO(3) comes out as the image of SU(2) under the
adjoint map (the double cover). Its generators equal `−2` times the standard
`so(3)` basis, because `Ad(exp(i t σ_k))` turns by `2t`; the bracket identity
holds to 9e-54.

<a id="lie-compile"></a>

### Compiling matrix products into gates

Above, the products of group elements are done in Arb on the circuit outputs.
`eml/lie_compile.py` compiles them too: `U(θ) = Π_k exp(i θ_k λ_k)` becomes one
circuit whose outputs are the real and imaginary parts of every entry. Complex
entries are pairs of real circuits, so the zero-safe total real gadgets apply,
and exact 0 and ±1 are known at compile time and cost nothing. Four reductions,
each measured on its own (`experiments/lie_compile.py`):

1. **Symbolic signs**: negation is free, and `a + (−b)` is one subtraction.
2. **Merged diagonal**: the diagonal factors commute, so their product is one
   phase per slot, summed in the exponent.
3. **Positive multiply**: `x · p` with `p > 0` known (constants, `cos θ` for
   `|θ| < π/2`) as `exp(x + log p) − exp(log(eˣ − x) + log p)`, splitting only
   `x`. This limits the off-diagonal parameters to `|θ| < π/2`, a
   neighbourhood of the identity.
4. **Gauss**: a complex product with three real multiplications.

| group | baseline | + signs | + merged diagonal | + positive multiply | + Gauss |
|---|---|---|---|---|---|
| SU(2) | 1,534 | 1,370 | 1,370 | 1,301 | 1,281 (83.5%) |
| SU(3) | 8,763 | 8,445 | 7,029 | 5,883 | 5,801 (66.2%) |
| SU(4) | 23,438 | 22,820 | 18,201 | 14,800 | 14,624 (62.4%) |
| SU(6) | 85,132 | 83,308 | 64,231 | 51,122 | 50,662 (59.5%) |

Every variant matches the product of Arb matrix exponentials at random `θ`
(SU(6): 1e-32 at 256 bits). The remaining cut sites (40 in SU(6)) are inside
the `cos`/`sin` gadgets, which rely on the principal branch; zero-safe real
trig gadgets would remove them.

<a id="symmetry"></a>

## Symmetries of the operator and its laws (2026-11-23)

`lean/EML/Symmetry.lean` (17 theorems, standard axioms only), `eml/symmetry.py`,
`experiments/exp8_symmetry.py`, notes in `experiments/exp8_symmetry_notes.md`.

- **Proved in Lean.** Periodicity `eml(a + 2πin, b) = eml(a, b)`; translation
  `eml(a, b e^{−t}) = eml(a, b) + t` for real `t`; conjugation commutes with
  `eml` off the cut and gains exactly `−2πi` on it, so a tree evaluated at `x̄`
  with the lower branch of `Log` throughout is the conjugate of the tree at
  `x` (every law therefore holds in both branch conventions); the swap
  `Log a − exp b = −eml(b, a)`; and the substitutions `x ↦ exp(L x)` (identity
  except at 0) and `x ↦ L(exp x)` (identity on the strip `|Im x| < π`).
- **Measured.** On the 116 `{1,x,y}` rules, the only automorphisms (x ↔ y and
  conjugation) fix every rule. The mirror map (swap children at every node)
  pairs 28 rules into 14 pairs. Over `{1,x,i}`, sending `i ↦ −i` breaks 23 of
  1,169 rules, and switching to the lower branch restores all of them.
- **Continuous symmetry.** No tree with at most 6 internal nodes over `{1,x,y}`
  is non-constant and invariant under rotations of `(x, y)`; the smallest known,
  `x² + y²`, has 39.
- **Soundness finding.** Four stored `{1,x,i}` rules were false; see
  [the flagged-probe fix](#flagged-probes).

The swap variant and the translation identity appear in Odrzywołek (2026) and
Stachowiak; the Lean statements and the measured facts are not in either, on a
first literature check.

<a id="operators"></a>

## Operators: the non-commutative layer (2026-11-24)

**Why a second operator is needed.** `eml` combines values, and complex values
commute. Exploratory checks (not part of the committed experiments) showed what
that rules out:
- **Quaternions.** No EML tree is j or k: EML values are complex, and in ℂ only
  ±i square to −1. Running EML on quaternions instead gives one imaginary unit
  (the one the branch convention picks for `log(−1)`). The span of 1, i, j is
  closed under exp, log and subtraction, so k is never reached.
- **Matrices.** Running EML on matrices (`expm`, `logm`) works cleanly for one
  matrix and anything commuting with it: it is EML on the eigenvalues. Inverses,
  one unitary `exp(iH)`, `√U`, and a commuting family of gates all work.
- **Products.** Every tree satisfies `F(Aᵀ, Bᵀ) = F(A, B)ᵀ` (471 of 471 trees),
  and the product `AB` does not. So no tree is the product of two
  non-commuting matrices; the multiplication gadget gives `exp(log A + log B)`.

Quantum mechanics needs non-commuting operators: with commuting gates only,
measured probabilities never change, and CHSH stays at most 2.

**The second operator is apply.** `eml/operators.py` adds a layer where
expressions act on expressions:
- **apply**: substitution `f(g)`, which does not commute;
- **d/dx**, with momentum `P = −i d/dx`;
- **multiplication by x**.

Composing linear maps by substitution is the matrix product, so qubit gates are
substitutions and a circuit is their composition. Derivatives are taken on the
operations (`+ − × ÷ exp log √` and the raw gate), where an exact zero stays
exact. Each expression then compiles to one EML circuit with total real
arithmetic, which is exact through 0.

`compile` is a homomorphism for apply. Compiling `f(g)` gives the same circuit
as substituting the compiled `g` into the compiled `f` (tested). So apply is a
structural operation on EML trees themselves: in the four-token plan it becomes
a fifth token, `@`.

Results (`experiments/quantum_operators.py`; Arb balls from the compiled
circuits at x ∈ {−1.7, −0.4, 0, 0.9, 2.3}):

| check | result |
|---|---|
| `[X, d/dx] f = −f` for four states, incl. a raw `eml` gate | ≤ 5e-53 |
| Weyl relation `T_a B_b = e^{−ab} B_b T_a` (real form, `B_b = e^{bx}`) | ≤ 3e-61 |
| oscillator `ψ_n = (x − d/dx)ⁿ e^{−x²/2}`, n ≤ 7: `Hψ_n = (n + ½)ψ_n` | ≤ 1e-51 |
| `ψ_n = H_n(x) e^{−x²/2}` against mpmath's Hermite at 60 digits | ≤ 4e-55 |
| `[a, a†] ψ_n = ψ_n`; `a ψ_0 = 0` (at x = 0 too) | ≤ 2e-41; 4e-66 |
| `XZ = −ZX` and `HZH = X`, gates as substitutions | 1e-75; 9e-68 |
| Bell state: `CNOT (H ⊗ I)` applied to the state 00 | 2e-71 |
| CHSH with Z, X and (Z ± X)/√2 at the Bell state | **2.82842712474619010 = 2√2** |
| largest eigenvalue of that CHSH operator | 2√2 (Tsirelson's bound) |
| CHSH with commuting observables (all Z) | 2 (the classical bound) |

**Lean** (`lean/EML/Operators.lean`, standard axioms only):
- `hasDerivAt_eval`: every tree is differentiable wherever its `log` arguments
  avoid the cut, with the derivative rule the Python side uses,
  `d eml(a, b) = exp(a)·a′ − b′/b`.
- `ccr`, `ccr_momentum`: `[X, d/dx] = −1` and `[X, P] = i` on every such tree.
- `weyl`: the complex Weyl relation `T_a M_b = e^{−iab} M_b T_a`.
- `phase_is_gate`: `e^{w} = eml(w, 1)`.
- `ground_state`: `(z + d/dz) e^{−z²/2} = 0`.

**Costs and limits:**
- Total multiplication exponentiates its factors. So the precision Arb needs
  grows quickly with nesting: the oscillator at x = 2.3 needed 256 bits for
  n ≤ 2, 2,048 for n = 5 and 32,768 for n = 7 (100 s). A state containing
  `exp(eˣ)` overflows at x = 2.3.
- `dual.derivative_tree` applied twice fails. Differentiating the insides of
  compact gadgets meets pieces that are constant on whole regions of the plane,
  so their derivative is 0 there, which the compact gadgets exclude. It is now
  iterative (no recursion limit); repeated derivatives go through
  `eml.operators`.
- Qubit amplitudes here are real. Complex phases need the compact (complex)
  gadgets.

<a id="apply"></a>

### Apply on sums, Riemann, Γ and integrals

A flat EML circuit writes every term of a sum, every factor of a product and
every step of a limit. Hash-consing shares equal subtrees, but the terms of
`Σ f(k)` are different trees, so a flat sum of n terms costs about n copies of
`f`. With apply, the step is written once:

```
state_{k+1} = F(state_k, params),   result = R(state_n, params)
```

`Fⁿ` is then `F` plus about `log₂ n` apply nodes (compose by squaring). That
is `eml/apply.py`, `Program`. Two sizes are reported, and they answer
different questions:
- **description**: the step, init and readout gates plus the apply nodes. This
  is what is stored, and what the four-token model reads and writes.
- **executed**: n × the input-dependent step gates, plus every constant once.
  This is the work, and apply alone does not reduce it; only a better formula
  does.

`experiments/apply_compression.py` (10 s; all values Arb):

| case | before | apply description | executed | value |
|---|---|---|---|---|
| Ramanujan π, 30 terms (term-ratio step) | 3,335 structural / 135,333 compiler | **572** (477-gate step, 8 apply) | 3,635 | 239.24 digits, as before |
| Lagarias `L_n` (RH), n = 64 | 93,970 (`rh.gap_t`) | **480**, the same step for every n | 17,113 | matches `rh.lagarias_value` |
| Lagarias, n = 8 / 16 / 32 | 1,710 / 6,250 / 23,970 | 477 / 478 / 479 | 2,329 / 4,441 / 8,665 | matches |
| Γ(2.5), 1,024 steps of `ladder.gamma_step` | flat `gammaSeq(1025)`: ~5·1025! gates (unary n!) | **80** | 50,209 | = gammaSeq(1025); 0.4% from Γ (Euler product, O(1/m)) |
| Γ, 7 steps | 161,397 (flat `gammaSeq(8)`, built) | 74 | 376 | = gammaSeq(8) |
| Simpson ∫₀¹ e^{−x²}, N = 128 | 22,235 (expanded flat) | **473** | 22,327 | error 3.0e-11 (N = 8: 2e-6; 32: 7.8e-9) |

What each case shows:
- **Ramanujan.** The executed work (3,635) matches the best flat circuit
  (3,428), and the description is 5.8× smaller than the structural circuit
  and 237× smaller than the compiler's.
- **Riemann.** Two separate gains:
  1. *A formula change.* `[d | n] = ⌊n/d⌋ − ⌊(n−1)/d⌋` is exact and uses the
     ladder's Lean-certified floor tree. It replaces the double
     roots-of-unity sum (quadratic in n) with one loop over d, so the
     *executed* gates drop 5.5× at n = 64.
  2. *Apply.* n becomes an input, so one 476-gate step serves every n, and
     the description grows only by `log₂ n` apply nodes.

  The statement "RH ⇔ L_n > 0 for all n ≥ 2" becomes one fixed step map plus
  an iteration count.
- **Γ.** The flat family's cost is dominated by `n!`, written as a unary
  integer (5k − 1 gates per integer k). Binary integers would bring the flat
  form down to roughly `n log n` gates, but it would still grow with n. The
  recurrent step needs no factorial at all.
- **Integration.** A quadrature rule is a sum, so it compresses the same way.
  The executed work is unchanged.

Caveat: the descriptions are programs, not single circuits, so running them
still takes n steps. The Lean semantics of programs, and a certified Lagarias
program, are in the next section.

<a id="programs-lean"></a>

### Apply programs in Lean, and RH as a program

`lean/EML/Programs.lean` gives programs a semantics and proves what the Python
`Program` assumed. A program is:
- a step `σ : Fin 3 → Tree`, a simultaneous substitution;
- an initial state;
- a readout tree.

Lean's `Tree` has three variables, so a program has three state slots.

| theorem | statement |
|---|---|
| `Program.eval_flat` | the flat tree (the step substituted n times) evaluates to the iterated step semantics |
| `binPow_eq` | composing by squaring (`F^(2m) = F^m ∘ F^m`, the `O(log n)` apply description) builds the **same tree** as n single substitutions |
| `Program.flat_defined` | the flat tree has no zero `Log` argument when the init, every step along the run and the readout are defined |
| `harmonic_run` | the step `(k, H) ↦ (k + 1, H + 1/k)` gives `(n + 1, H_n)` after n steps (Mathlib's `harmonic`) |
| `sigma_run`, `partialSigma_eq` | the step `(d, s, n) ↦ (d + 1, s + d·(⌊n/d⌋ − ⌊(n−1)/d⌋), n)` gives `σ(n)` after n steps (Mathlib's `σ 1`) |
| `lagarias_program` | for every `n ≥ 1`, the readout `H + exp(H)·log(H) − s`, applied to the two programs, is defined and equals `H_n + exp(H_n) log H_n − σ(n)` exactly |
| **`rh_program_iff`** | "every program value `L_n`, `n ≥ 1`, is ≥ 0" **⇔** `LagariasCriterion` |

All of these depend only on `propext`, `Classical.choice` and `Quot.sound`; no
file contains `sorry`. The gadgets are the certified total ones:
- `addTotal`, `subTotal` and `mulTotal`, which hold for all reals;
- the positive reciprocal;
- `frac` and floor, which hold for every real.

So no intermediate value can hit an excluded point.

The chain is:

> RH ⇔ (Lagarias 2002, not formalized) `LagariasCriterion` ⇔ (Lean,
> `rh_program_iff`) every value of one fixed-size EML program is ≥ 0.

`RH.lean` had listed the second link as "not proved" for its roots-of-unity
family; for the program form it is now a theorem. The literature link, and RH
itself, remain open.

<a id="forall"></a>

### Where "for all" lives

An EML tree is a term, and terms have no quantifier node. The universal
quantifier enters one level up, in the **identity judgement**: the law
`T₁ = T₂` means `∀ x, T₁(x) = T₂(x)`, and Exp 8 mines exactly these sentences.
`lean/EML/ForAll.lean` shows that this one judgement already carries every
`∀` over the integers:

- `int_forall_iff_real`: `∀ n ∈ ℤᵏ, P(n) ≠ 0` holds iff
  `∀ x ∈ ℝᵏ, P(x)² + Σ sin²(π xᵢ) ≠ 0`. This is Richardson's device:
  `sin(πx)` vanishes exactly at the integers.
- `ne_zero_iff_exp_log`: `z ≠ 0` iff `exp(log z) = z`, so "never zero" is an
  equation.
- `pi1_iff_identity`: combining the two, a Π₁ sentence of arithmetic is one
  identity, `exp(log G(x)) = G(x)` for every real x. The file also proves
  "no integer squares to 2" in this form.

`exp`, `log`, `sin`, `π`, `+` and `×` are all certified EML circuits.
Davis, Matiyasevich and Robinson (1976) showed RH equivalent to the
unsolvability of one explicit Diophantine equation, so RH is a single EML
identity in finitely many real variables. That polynomial is large and is not
written out here. The same device is why equality of EML trees is undecidable
(Richardson 1968): an algorithm deciding these identities would decide Π₁
arithmetic, RH included.

`experiments/forall_identity.py` (25 s, Arb) builds `G(x) = (x² − c)² +
frac(x)²` as one EML circuit (328–345 gates) and probes "no integer squares
to c":

| c | statement | random probes failing (of 1,000) | integer probes failing |
|---|---|---|---|
| 2, 3, 5 | true | 0 | none |
| 4 | false | **0** | −2, 2 |
| 9 | false | **0** | −3, 3 |

The false statements pass every random probe. Their counterexamples sit on a
set of measure zero (the integers), so probing cannot establish a ∀-identity.
This is the flagged-probe lesson at its sharpest, and it is why Lean, not the
probes, is the arbiter.

<a id="experiment-9"></a>

## Experiment 9 · Toward a language model of mathematics on four tokens

**The alphabet.** Every tree over `{1, x, y}` is a string over four tokens,
`E 1 x y`, written in prefix order: `E` is binary and the rest are leaves, so
no brackets are needed. `eml(x, 1)` is `E x 1`. A tree with `n` internal nodes
is `2n + 1` tokens, and the string is valid exactly when a counter (+1 for `E`,
−1 for a leaf, starting at 1) first reaches 0 at the last token. A decoder that
masks tokens by this counter can only emit valid trees. The string and the
tree's Gödel number (`eml/godel.py`, Cantor pairing of shape and leaves)
determine each other, so the model's output is the exact object that the
evaluators and Lean check.

**What the alphabet costs.** Length grows quickly: `x + 1` is 27 tokens, `i` is
67 and `π` is 97, while Ramanujan's 30-term sum is 1,252,997 tokens as a written
tree but 3,335 gates as a circuit. So the model should read and write the
**circuit**, not the written tree: the four tokens plus back-references to
earlier gates, and learned macros on top, the way byte-level language models
use learned merges. `eml/vocab.py` already learns such macros from the
corpus with no hints and rediscovers `exp`, `Log`, `a − b`, `b/a`, `2` and
`−1`. Each macro expands to four-token strings, so Gödel numbers and Lean
bindings stay exact.

**What makes it trainable.** Every output can be checked mechanically, at
three grades: an Arb ball enclosure in microseconds to milliseconds
(`eml.circuit`), a branch-exact value (`eml.exact_eval`), and a Lean theorem
(`certify_laws`). The corpus can therefore grow by generate → check → keep,
with a verified signal at each step instead of human labels.

**The steps.**

1. **Corpus.** Serialize every class, identity and rule to four-token strings:
   the Exp 8 identities over `{1,x,y}` and `{1,x,i}` with their domain strata
   as tags, the dictionary's 678 Fungrim circuits, and the gadget and ladder
   circuits. Hold out every tree of size 7 (2.8M over `{1,x,y}`), which can be
   enumerated exactly, so the test set has ground truth.
2. **Tokenizer study.** Compare sequence length and held-out loss for raw
   prefix strings, circuits with back-references, and learned macros.
3. **Three tasks, one small decoder.** (a) Given the left side, write a
   smaller equal right side (simplification). (b) Given values at the probe
   points, write a tree with those values (inverse search). (c) Given a
   circuit, write the next rewrite from the rule book (proof step). Constrained
   decoding guarantees valid trees; the verifiers score them.
4. **Comparison (the CLAUDE.md protocol).** The model is adopted only if, at
   equal compute, it reaches more Lean-verified solutions, or explores fewer
   candidates before the first one, than the cost heuristic on unseen
   families and larger sizes.
5. **Self-improvement on the open gaps.** Generate, verify in Arb, confirm
   exactly, and train on what survives, aimed at `−x ∈ [13, 16]`,
   `i ∈ [20, 33]`, `π ∈ [20, 48]` and the minimal SO(2)-invariant tree
   (between 7 and 39 nodes).

Non-commutative mathematics (operators, matrices, quantum gates) needs one
more token, **apply** (`@ f g` = `f(g)`): see [Operators](#operators).

<a id="exp9-results"></a>

#### First results (2026-11-24)

**Corpus** (`eml/corpus.py`, `experiments/exp9_corpus.py`, 154 s; written to
`corpus/`, git-ignored and regenerable):
- *Every tree.* `AllTrees` enumerates every tree over `{1, x}` up to 8
  internals: 862,118 trees, with branch-exact values at the eight wide probes.
- *Classes.* 560,220 function classes. Through size 6 the class counts equal
  `funclib`'s exactly. At sizes 7 and 8 there are 0.05% more, because members
  carry their own rounding and exactness where funclib keeps one
  representative.
- *Splits.*
  - train: the 15,472 classes whose minimal tree has at most 6 internals;
  - test: 300 classes of minimal size 7 and 300 of size 8, drawn with a
    fixed seed (unseen functions *and* larger trees);
  - pool: the remaining size-7 and size-8 classes, as targets with no answers
    attached.
- *Laws.* The 1,289 Exp 8 basis rules are exported with their domain strata
  and Lean status.
- *Few small identities.* Over `{1, x}` almost every small tree is its own
  function: only 264 trees of size ≤ 6 equal a smaller one. Simplification
  data is thin at these sizes.
- *Tokenizer study.* On test trees, prefix strings average 16.0 tokens,
  circuits with shared subtrees 7.1 nodes, and 16 learned macros 6.4 tokens.

**Ranker comparison** (`eml/rankers.py`, `experiments/exp9_rankers.py`, 41 min
on CPU). The task is inverse search: given only a function's values at the
eight probes, find a tree over `{1, x}` that computes it. All three rankers
order the same 862,118 candidates. The cost of a target is the expected number
of candidates checked before the first verified solution, with random
tie-breaking.

| ranker | val: unseen functions, training sizes (median / ≤ 100 / ≤ 1,000) | **test: unseen functions, larger trees** (median / ≤ 100 / ≤ 1,000) |
|---|---|---|
| cost order (every exhaustive search here) | 11,686 / 1% / 4% | 175,718 / 0% / 0% |
| whole-tree ID embeddings | 11,513 / 0% / 0% | 431,502 / 0% / 0% |
| **compositional tree encoder** | **20 / 84% / 97%** | **34 / 68% / 90%** |

On test, the tree encoder's median is 22 at size 7 and 60 at size 8, against
75,046 and 496,038 for cost order. 98% of test targets are solved within
10,000 candidates.

What it means:
- **The adoption rule is met for ranking.** The compositional encoder reaches
  verified solutions with about 5,000× fewer candidates on unseen, larger
  functions.
- **ID embeddings fail as predicted.** Every test tree is an ID never seen
  in training, so the lookup table has nothing to say about it and ranks
  worse than cost order.
- **What the encoder sees.** It reads only the candidate's *structure*, never
  its values (those would be the verifier itself). One encoder pass covers
  all candidates (in about 1 s), then a dot product per target.
- **A caveat on ranking.** At these sizes, evaluating every candidate once and
  looking the target up (funclib's dynamic program) is still cheaper. The
  ranker shows that the function-to-structure map is learnable and
  generalizes to larger trees. The payoff is generation beyond the
  enumerable sizes, which is the decoder's job.

**Decoder and self-improvement** (`eml/decoder.py`,
`experiments/exp9_decoder.py`, 61 min on CPU):
- *The model.* A 659k-parameter GRU reads the eight target values and writes
  the tree in `E 1 x` prefix tokens.
- *Constrained decoding.* Every output is a valid tree with at most 8
  internals.
- *Search.* Best-first by probability. Every completed tree is verified.
  The budget is 10,000 trees per target.
- *Round 0, the clean protocol.* Trained only on the 15,301 good trees of
  size ≤ 6 in training classes.
- *Rounds 1 and 2.* Search 3,000 *pool* targets (classes of size 7 and 8,
  never test, no answers given). Keep the verified trees, and retrain on them
  plus the training trees.

| | test size 7: solved / median | test size 8: solved / median | all test: ≤ 1,000 | val: solved / median |
|---|---|---|---|---|
| cost order (same budget) | 0% / 75,046 | 0% / 496,038 | 0% | 20% / 11,686 |
| decoder, round 0 (trained on ≤ 6 only) | **92% / 670** | 15% / > 10,000 | 31% | 100% / 56 |
| round 1 (+318 self-found trees) | 92% / 199 | 62% / 4,909 | 51% | 100% / 51 |
| round 2 (+1,232 self-found trees) | 90% / 145 | **74% / 1,559** | 59% | 100% / 48 |

The cost-order row is the expected position from the ranker study. Its
"solved" is within the same 10,000-tree budget.

- **Generation works.** From values alone, the round-0 decoder writes a
  correct minimal tree for 92% of unseen size-7 functions within 10,000
  checked trees. Cost order checks 75,046 trees at the median. Every
  solution it found has the target's minimal size.
- **Size 8 is where the loop pays.** Round 0 solves 15% at size 8. Training
  on its own verified finds (pool targets only, never test) lifts this to
  74%, and the test median falls from > 10,000 to 1,559.
- **What changes after round 0.** From round 1 on, the model has trained on
  size-7 and size-8 trees it found itself. So test is still unseen
  *functions*, but no longer larger *trees* than in training.
- **It does not yet beat the ranker.** The tree encoder ranking complete
  trees (median 34) is still ahead of the decoder (median 478 at round 2).
  The decoder must commit to the root token first, while the encoder sees
  the whole tree. Combining them, by using the encoder to score partial
  trees inside the search, is the next step (FUTURE.md). So is a transformer
  decoder on a GPU, aimed at the open gaps beyond the enumerable sizes.

**At scale, on a GPU** (`experiments/exp9_scale.py`,
`scripts/runpod_exp9.sh`; one RTX 4090, 3.3 h, $2.92). The decoder writes
candidates, and the tree-encoder ranker reorders them: verify in order of
ranker score + α·decoder log-probability. α is chosen on held-out classes;
α = 0 is ranker score alone. Test targets are classes whose minimal size is
one larger than every training tree. The ranker is trained on trees ≤ 8 with
a full softmax. Budget: 10,000 candidates per target; censored above that.

| method (decoder train data, reranking α) | test | best held-out loss | in first 10,000 | ≤ 10 | ≤ 100 | median |
|---|---|---|---|---|---|---|
| GRU 0.7M (571k trees ≤ 8), α = 0 ablation | size 9 | 0.218 | 22% → 32% | 15% → 21% | 21% → 31% | > 10,000 |
| transformer 5M (571k ≤ 8), α = 0 ablation | size 9 | 0.141 (overfits after) | 74% → 81% | 41% → 45% | 64% → 69% | 21 → **16** |
| transformer 5M (3.58M ≤ 9), α = 0 ablation | size 10 | 0.146 | 45% → 50% | 14% → 16% | 34% → 39% | > 10,000 |
| transformer 26M (3.58M ≤ 9), **validation-selected α = 4** | size 10 | **0.084** | 75% → 81% | 8% → 13% | 31% → 35% | 416 → 262 |
| transformer 26M (3.58M ≤ 9), α = 0 ablation | size 10 | | 75% → 81% | 23% → 22% | 56% → 58% | 72 → 60 |
| *ranker alone, all 5.84M trees* | size 9 | | 99% | 47% | 77% | 13 |
| *ranker alone, all 40.2M trees* | size 10 | | 93% | 14% | 45% | 132 |

Arrows are round 0 → after one self-improvement round (4,000 pool classes of
the test size, verified finds only). The loss floor (several minimal trees
for one function) is about 0.002 nats/token.

- **The data was the limit, not the model.** On 571k trees the 5M
  transformer's held-out loss bottomed at 0.141 after ~27 epochs, then rose
  while training loss fell. With every minimal tree ≤ 9 (3.58M), neither
  transformer overfit, and the 26M one reached 0.084, still falling.
- **With α chosen as specified, decoder + ranker does not beat the exhaustive
  ranker.** At size 10 after one round, the validation-selected α = 4 solves
  12.6% of targets within 10 candidates and 35.4% within 100 (median 262),
  against 14.2%, 45.2% and 132 for the ranker scanning all 40.2M trees
  (`experiments/exp9_scale_g10_t512x8_summary.json`). The α = 0 ablation,
  which was not the validation choice, does better at small budgets (22.4%,
  58.0%, median 60) but solves fewer targets by 10,000 (81.4% vs 93.4%). Ranks
  count candidates verified, not compute: the decoder generates a list per
  target, while the ranker scores 40.2M pre-embedded trees. Claiming a win
  needs a pre-registered α, fresh test classes, several training seeds and a
  wall-clock comparison. Beyond size 10 the exhaustive scan is not available;
  the pair is.
- **The size-9 GRU / 5M-transformer comparison is not compute-matched.** Both used a
  2,000-candidate pool budget, but the transformer trained for 1,790 s
  (30,000 steps) against 214.7 s (20,000 steps) and its pool search took
  738 s against 200 s, with different learning rates and parameter counts and
  one training seed each. It shows higher yield for that configuration, not
  an architecture effect.
- **Coverage is what grows with model size.** The share of targets with a
  solution among the first 10,000 decoded trees went 22% → 74% (GRU → 5M, size
  9) and 45% → 75% (5M → 26M, size 10). The ranker then moves the solution
  near the top.
- **α tuned on same-size classes is too high for larger targets.** The
  decoder's probabilities are least reliable outside its training sizes. The
  code compares only the selected α and α = 0; α = 0 does better at budgets
  10 and 100 on every test, and the two tie on coverage within 10,000.
- **Every solution found is a minimal tree for its signature class.** A class
  is defined by quantized values at eight probes, and a hit is a class-ID
  match, not a proof of functional equality.
- Next: a bigger decoder on trees ≤ 10 (34M more trees at size 10), the ranker
  retrained on ≤ 9, and targets beyond enumeration (the open gaps).

A transformer can itself be written in this alphabet: the block above is a
10,613-gate circuit, and its gradient comes from `eml.dual`. That is a
statement about expressiveness, not a plan to train through EML gates.
[Experiment 9 protocol](CLAUDE.md) · [Research gaps](DISCOVERIES.md)

## Formal verification

An optional [Lean verifier](lean/README.md) checks exact complex identities with
explicit domain assumptions and nonzero logarithm inputs. It accepts serialized
trees or existing registry tokens and integrates with both Experiment 5 drivers
through `--lean-domain`. Numerical matches remain distinct from formal proofs.

## Discovery dashboard

Run the local, read-only **EML Observatory**:

```bash
python -m eml.dashboard
```

Open http://127.0.0.1:8765 to search the registry, explore expression trees, and
inspect domain-specific Lean certificates. The proof library also includes deeper
constructions outside the numerical registry and attempts that remain unproven.
The included `proofs/` catalog was generated by actual Lean checks; these local
records are not signed attestations. To rebuild it with your installed toolchain:

```bash
python -m eml.certify_registry --lake lake
```

With the temporary development toolchain, set `ELAN_HOME=/tmp/eml-elan` and pass
`--lake /tmp/eml-elan/bin/lake`. Rebuilding proofs leaves `registry.db` unchanged.
See [the verifier guide](lean/README.md) for assumptions and certificate checking.

## Conjecture discovery workbench

The dashboard's conjecture queue compares different EML constructions generated
by bounded composition of verified seed trees. It records separate discovery and
holdout evidence, then attempts a fresh Lean proof of equality and definedness
for both trees under the selected domain. Seed certificates are provenance;
their assumptions do not automatically transfer to new compositions.
Validated, verified queue results also supply both constructions as seeds for
subsequent runs. Numerical candidates and failed proof attempts are excluded
from that feedback step.
Recognized exp/log cancellations and simple arithmetic rewrites are hidden by
default. Enable **Show known simplifications** to inspect the historical proof
attempts. This classification does not certify a formula when its branch or
nonzero conditions are missing. A fresh search may legitimately find no
unexplained relationships.

```bash
# Generate candidates and attempt proofs with your installed Lean toolchain.
python -m eml.conjectures --domain x_positive

# Explore numerical conjectures without running Lean.
python -m eml.conjectures --domain x_gt_e --no-prove
```

Use `--lake /tmp/eml-elan/bin/lake` with `ELAN_HOME=/tmp/eml-elan` for the
temporary development toolchain. Records live in `conjectures/`; refresh the
dashboard to load them. The registry is read-only throughout this workflow.

`numerical_candidate` means finite tests matched, `verified` means Lean accepted
the domain-specific theorem, and `unproven` means the current proof attempt did
not succeed. A numerical counterexample rejects a proposed equality; a failed
proof attempt does not. These records establish neither historical novelty nor
completeness of the search. The current generator searches bounded compositions
of exp/log and EML, rather than arbitrary mathematical statements.

## Constants from the leaf 1

The constants panels distinguish a constant-only search result from derived
construction recipes. No π, i, 7, or 37 leaf is introduced.

```bash
python -m eml.pi_search
python -m eml.pi_verify
python -m eml.certify_constants
```

`pi_search` finds a negative real EML constant and forms a tree whose imaginary
component is −π. `pi_verify` checks the scoped projection and Euler-link
theorems. This projection is distinct from a real-valued π construction.
`certify_constants` binds each Python construction to a Lean tree by definitional
equality, checks its definedness and exact value, and records the axiom audit.
The integer constructions use a derived subtraction template and repeated
successors. The complex constructions use derived logarithms, subtraction, and
exponentials, with every intermediate logarithm's nonzero condition checked.

These are finite expressions in the supplied EML operator; they reconstruct
known constants rather than establish mathematical novelty or derive circle
geometry. Raw floating evaluation can cross a logarithm branch cut and return
the opposite sign for i. The displayed raw numerical value is separate from the
exact Lean certificate. The temporary toolchain requires the same `ELAN_HOME`
and `EML_LAKE` settings as the verifier.

## Arithmetic and trigonometry milestones

`eml.real_arithmetic` builds negation, addition, subtraction, and multiplication
for arbitrary real operands, including zero. Positive multiplication,
reciprocal, and division require positive operands. `EML.RealArithmetic`
proves both definedness of every internal logarithm and the exact operation.
These operations are derived EML trees, not new leaves. General multiplication
currently expands to 5,663 nodes; exact expressibility does not guarantee a
small or numerically stable recipe.

The dashboard calculator also offers certified `exp(x)` and positive `ln(x)`
recipes. For example, choose `ln(x)` and enter `7` to evaluate approximately
`1.945910149055313`. The universal function theorem certifies the recipe's
meaning, not the decimal's rounding error.

```bash
python -m eml.certify_functions
python -m eml.certify_trigonometry
python -m eml.math_benchmarks --pretty
```

The trigonometry construction starts with `i*x` on the closed real interval
`[0,1]`. Its positive scale decomposition avoids taking `log(x)` at zero.
The sine and cosine recipes use Euler's formulas and nonzero coefficient
products. Each displayed proof record binds the exact Python AST to its Lean
definition. The dashboard's **From constants to functions** panel displays
the current certificates and their domains; a pending recipe is not certified.

The deterministic benchmark suite checks arithmetic boundaries, sampled sine
and cosine values, parity, and the Pythagorean identity. Numerical passes,
skipped samples, failures, and complexity limits remain separate from proofs.
These are known mathematical targets for measuring capability; the suite does
not label them new discoveries. Its saved dashboard report is
`math_benchmarks/latest.json`.

<a id="related-work"></a>

## Related work

Checked 2026-12-08 against the primary sources where accessible; BibTeX in
[`docs/references.bib`](docs/references.bib). Items marked *(secondary)* were
confirmed only through abstracts or citing papers.

- **The operator and its 2026 follow-ups.** Odrzywołek (arXiv:2603.21852;
  Table 4 gives direct-search sizes under the paper's conventions, see
  Experiment 7) and *Diversity of EML-type operators* (arXiv:2609.11210, which
  overlaps any operator census); Stachowiak on the algebraic structure
  (arXiv:2604.23893); Carney on inexpressibility and computability of EML
  numbers (arXiv:2605.01636); Germany, Abdo and Bakarji on EML trees as
  universal approximators (arXiv:2606.23179); Gupta and LaGrow on
  recoverability bias in differentiable symbolic regression
  (arXiv:2604.23256); R. Smith's Khovanskii-monodromy argument that a branch
  of the generic quintic is not an EML term (stylewarning.com, Apr 2026); the
  Monogate Lean library (monogate.org). arXiv:2604.13871 was withdrawn and is
  not cited as a result.
- **Rule inference.** Ruler (Nandi et al., OOPSLA 2021), Enumo (Pal et al.,
  OOPSLA 2023), TheSy (Singher and Itzhaky, CAV 2021), colored e-graphs
  (Singher and Itzhaky, arXiv:2305.19203) and CHOMPY (A. Cheung, Nandi and Lerner,
  FMCAD 2026), which synthesizes conditional rewrite rules. What is specific
  here is branch-cut and unwinding-number guards over ℂ with Lean binding,
  not conditional rule inference in general.
- **Finite bases.** Wilkie (1981, publ. 2000) and Gurevič (1990) for
  positive-integer exponentiation *(secondary)*; van den Dries (1984) and
  Henson–Rubel (1984, *secondary*) for exponential polynomials over ℂ, whose
  true identities follow from the exponential-ring axioms together with the
  true relations among constants; Burris–Yeats (2004) survey *(secondary)*.
- **Undecidability.** Richardson (1968) and Laczkovich (2003), who removes π.
  A single-operator principal-`Log` encoding of floor or Π₁ sentences was not
  found in the seven EML papers checked; that is not a full search.
- **Results outside the core method.** Optimal exact quantum query algorithms
  for every 3-bit Boolean function and a numerical (SDP) census of all
  functions on ≤ 4 bits (Montanaro, Jozsa and Mitchison 2015) and
  superlinear exact separations (Ambainis 2013); optimized splittings
  (Omelyan, Mryglod and Folk 2002; Blanes and Moan 2002) and quantum product
  formulae (Morales et al. 2025, arXiv:2210.15817); commutative 3×3 products
  (Makarov 1986 *(secondary)*, Rosowski 2019) and `A·Aᵀ` (Dumas, Pernet and
  Sedoglavic 2020); the 4/3 Held–Karp family (Williamson 1990, Goemans 1995,
  Boyd–Carr 2011); the 447-tuple for the second Hardy–Littlewood conjecture
  (Engelsma 2005 *(secondary)*; Hensley–Richards 1974).

## Reference

Odrzywołek, A. (2026). *All elementary functions from a single operator.* arXiv:2603.21852v2.
