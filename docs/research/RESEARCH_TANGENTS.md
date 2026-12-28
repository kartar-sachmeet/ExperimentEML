# Research Tangents Audit

- **Date:** 25 December 2026 (`HEAD` `838fe60`, `3,189` tracked files)
- **Scope:** Full-repository read-only audit of research tangents that stopped at an idea, toy demo, or inadequate experiment — deduplicated across aliases, historical handoffs, errata, and follow-up studies. Documentation and evidence review only (no experiments launched, no spend).
- **Companion Note:** [Wave Direction](WAVE_DIRECTION.md) (pre-registered `100K` multi-seed plan for inference folding, spectral weight generation, and damped-wave recurrence, separated from the killed `R3-2` complex-linear LM path).
- **Key References:** [Start Here](../../START_HERE.md) · [Handoff](../../HANDOFF.md) · [Errata](../../ERRATA.md) · [Trust Boundary](../../TRUST_BOUNDARY.md) · [Kill-Test Report](../../EXPERIMENT_EML_KILLTEST_REPORT.md) · [Feedback Audit](../FEEDBACK_AUDIT.md) · [Tool Routes](../TOOL_ROUTES.tsv)

---

## 1. Classification Summary & How to Read This Audit

Every candidate tangent was traced through aliases, later follow-ups, [ERRATA.md](../../ERRATA.md) (`E-001`–`E-009`), [CLAUDE_AUDIT_R2_SHOTS_AND_SPACEX.md](CLAUDE_AUDIT_R2_SHOTS_AND_SPACEX.md), and the 25 December gap-resolution reports before classification:

- **Section A — Untested Ideas (`A1–A10`):** Proposed or sketched in docs, handoffs, or code, never experimentally tested.
- **Section B — Weakly Tested / Toy Demos / Inadequate Experiments (`B1–B13`):** Ran only at toy scale, on synthetic data, single seed, missing matched baselines, or float-hook approximations without hardware-exact / external verification.
- **Section C — Blocked Ideas (`C1–C8`):** Stopped by an explicit mathematical obstruction, hardware/telemetry boundary, foundry NDA, shuttle lead time, or missing local infrastructure.
- **Section D — Adequately Tested Negative or Superseded Ideas (`D1–D18`):** Closed with decisive evidence. **Do not re-run any item in Section D without stating explicitly what mechanism changed.**

---

## 2. Top-Ranked Shortlist to Revisit Next

Ranked by expected technical/commercial leverage per dollar and cleanliness of the falsification gate:

| Rank | Tangent(s) | Why Revisit Now | Cost |
|---:|---|---|---|
| **1** | **Exact-Integer 7B/8B `W4-Log4-g32` + GSM8K-300 + Centered `FP8-E4M3` & Integer Cal-NLL `alpha` Selector** (`B5` + `A7`) | `W4-Log4-g32` just cleared `PASS_LOG4_G32_FOR_7B` and `Log8-center8` matched working `BF16` (`251/300` vs `250/300`) on GSM8K-300 — closing the float-hook-to-exact-integer gap (plus fair centered `FP8-E4M3` and exact-integer `alpha` selection) makes the flagship 7B/8B result hardware-exact and audit-proof. | `~$5–$15` H100 *(needs approval)* |
| **2** | **`$0` Silicon Closure: Re-Route 45 nm `64×4` R2 Tile with 29-bit Widths + SDF Glitch Power & Repair Shot 4 IHP 130 nm SRAM Tile** (`B8`) | Highest-leverage `$0` hardware cleanup: puts the adopted `-1,600` FF (`-9.31%`) 29-bit narrowing into the full 16-macro `64×4` tile with SDF glitch power, and promotes Shot 4 out of "routing prototype" status (`0` DRC, powered PDN, `0` cap/slew viols, Log4+Log8 parity). | `$0` local Docker |
| **3** | **AWS F2 `B=2` / `B=4` + `R1_ROM_ROPE_CACHE` Vivado Closure & Whole-Board Energy Telemetry Boundary** (`B7` + `C1` + `C2`) | `$0` Verilator proved `R1_ROM_ROPE_CACHE` cuts DDR4 `constant_lines` `-84.43%`, directly targeting the `91.3 ms/user` wall; closing Vivado VU47P P&R + physical `f2.6xlarge` verification settles physical latency/bandwidth scaling (while true whole-board J/token requires an owned board with shunt/wall telemetry). | `~$5–$15` AWS *(needs approval)* |
| **4** | **Commercial Gate Closure: `eml-certify` v3 (C++/CUDA/Reductions/Block-FP8) & `eml-fast-bilinear` Gate 1–2 Literature + Prover Profile** (`B12`) | Directly unblocks the #1 commercial wedge ([COMMERCIAL_PORTFOLIO.md](../../EML-based%20Products/COMMERCIAL_PORTFOLIO.md)) after Phase 0 Rule 2 stopped on pure-Python elementwise activations, and cleanly settles whether `eml-fast-bilinear` clears `≥ 1.10×` end-to-end prover speedup. | `$0` local |
| **5** | **`$0` Pure-Math Flagship: Compiled E-Graph (`egglog`/Rust) for `n=7..8` + Unified Proof-Retrieval Manifest + Infinite-Magma Search for `law_7..law_9`** (`A3` + `C3`) | Eliminates the `95%` Python e-graph timeout artifact at `n=7`, unifies the 5 diverging lawbooks (plus staircase manifest) for `LemmaIndex`, and attacks the exact algebraic frontier (`law_7..law_9`) where finite counter-models are provably impossible. | `$0` local |
| **6** | **Pre-Registered 3-Seed GPU `Decoder + Ranker (alpha = 0)` at Size 10 + High-Readiness Lean Modules (`EML.Tropical`, `EML.Category` `P2`)** (`B6` + `A1`) | Settles the unresolved Exp 9 neural-search hypothesis at matched scale (3 seeds, wall-clock included) while harvesting high-synergy Mathlib formalizations (`lseTree` ReLU limit and syntactic `inL`-path strictification). | `$0` Lean / `~$8–$15` GPU *(needs approval)* |

*(See also [Wave Direction](WAVE_DIRECTION.md) for the pre-registered `$0` `100K` multi-seed plan testing spectral weight factorization and damped-wave recurrence against matched low-rank, real-decay, and `Real Grouped INT4` controls.)*

---

## 3. Section A — Untested Ideas

### A1. Categorical & Higher-Algebraic EML Programme (`EML.Category`, `EML.Tropical`, `EML.HopfTrees`, `EML.Differential`, `eml_p`, Octonion Flip-Graph, Free Probability, Gromov $\delta$, Diagrammatic Proposer)
- **Original source:** [CATEGORY_THEORY_AND_ALGEBRAS.md](../CATEGORY_THEORY_AND_ALGEBRAS.md) (§2.4(a)–(g), §3.1–§3.5, §4.2–§4.5, §5 Milestones `C1–C4`, `T1–T2`, `H1–H2`, `D1–D2`, `W1`, `P1–P6`, `R1–R2`).
- **Strongest follow-up evidence:** Two slices were later built independently: [TreeN.lean](../../lean/EML/TreeN.lean) (`Fin n` trees) and [Covering.lean](../../lean/EML/Covering.lean) + [CoveringLaws.lean](../../lean/EML/CoveringLaws.lean) (§3.2(vi)), plus a 30-law $M_2(\mathbb{C})$ probe in [run_full_verified_math_discovery.py](../../experiments/run_full_verified_math_discovery.py). None of `EML.Category` (uncompiled sketch with `sorry`), `EML.Tropical`, `EML.HopfTrees`, `EML.Differential`, `eml/lawvere.py`, `eml/defect.py`, `eml/tropical.py`, `eml/free_model.py`, `eml_p`, octonion flip-graph (`R2`), Gromov $\delta$, or hypergraph/2-cell derivation proposer (`P3`) were built or tested.
- **Missing decisive test:** Whether any categorical/algebraic layer produces a working Lean certificate (`EML.Tropical` ReLU limit, `EML.Category` left-whisker strictification) or improves basis-new discovery rate $N(P, C)$ at equal compute.
- **Smallest useful experiment:** (1) Compile `EML.Tropical` (`T1–T2`) + `eml/tropical.py` (`P5`) and run the tropical-shadow necessary filter on all 1,475 `n≤7` real-line rules; (2) test `eml/defect.py` (`P2`) syntactic `inL`-path strictification against `ruler.select(..., unwinding=True)` on `n≤6` and `n≤7`.
- **Baseline / Metric / Pass-Stop:** Baseline: current `ruler.select` / `laws.py` filters. Metric: `0` false rejections of Lean-proved laws + fraction of unwinding checks discharged syntactically. Pass: `0` false rejections and `≥ 50%` syntactic discharge; stop if `< 10%` or unsound.
- **Cost & Priority:** `$0` local · **Medium** (`High` for `P2`/`T1–T2`; `Low` for `eml_p`/octonions/Gromov $\delta$).

### A2. MAP-Elites + Island-Model GA Law Evolution Campaign
- **Original source:** [map_elites_laws/README.md](../../map_elites_laws/README.md), [evolve.py](../../map_elites_laws/evolve.py), [CATEGORY_THEORY_AND_ALGEBRAS.md](../CATEGORY_THEORY_AND_ALGEBRAS.md) (§1.1, §4.4, `P4`).
- **Strongest follow-up evidence:** Only [test_map_elites.py](../../map_elites_laws/test_map_elites.py) (mocked + minimal Lean smoke test) exists; zero evolution runs or archives (`map_elites_laws/output/`, `archive.json`, `evolution_summary.json`) were ever executed.
- **Missing decisive test:** Whether MAP-Elites + Island GA beats [law_proposer.py](../../eml/law_proposer.py) on **basis-new** (e-graph non-derivable) Lean-proved laws and niche coverage at equal Lean-check budget.
- **Smallest useful experiment:** Run `map_elites_laws/evolve.py` for 4 generations (`--min-size 7 --max-size 10`, capped at `480` Lean checks matching `exp9_law_proposer.py`) across 3 seeds.
- **Baseline / Metric / Pass-Stop:** Baseline: [exp9_law_proposer.py](../../experiments/exp9_law_proposer.py) at `480` Lean checks. Metric: basis-new Lean-proved laws + reachable niches `/49`. Pass: `≥ 1.5×` basis-new laws or `≥ +10` new niches at equal Lean wall-time; stop if `≤ 1.0×`.
- **Cost & Priority:** `$0` local · **Medium**.

### A3. Compiled E-Graph (`egglog`/Rust) & Unified Read-Only Proof-Retrieval Manifest (Flat + Staircase)
- **Original source:** [FEEDBACK_AUDIT.md](../FEEDBACK_AUDIT.md#L54-L67), [DISCOVERIES.md](../../DISCOVERIES.md) (§D.2, §D.6), [FUTURE.md](../../FUTURE.md#L170-L175), [HANDOFF.md](../../HANDOFF.md#L525), [STAIRCASE_LAW_ENGINE.md](STAIRCASE_LAW_ENGINE.md) (§4.3).
- **Strongest follow-up evidence:** [lean_laws.py](../../eml/lean_laws.py) ([lean_manifest.json](../../laws/lean_manifest.json)) binds Exp 8/9 flat rules, and [verified_rewrites.py](../../eml/verified_rewrites.py) replays 4–8 allowlisted rules. However: (1) `LemmaIndex` ([proof_synthesizer.py](../../eml/proof_synthesizer.py#L205)) still misses the 81 `CrackedLaws.lean` upgrades and later books; (2) `EML.CoveringLaws` has no staircase manifest; (3) the Python e-graph timed out on **`3,107 / 3,269` (`95%`)** of `n=7` saturations (`DISCOVERIES.md` line 40), inflating `n=7` basis/Wilkie counts.
- **Missing decisive test:** Manifest-backed vs legacy `LemmaIndex` retrieval on unseen families; `egglog`/Rust saturation on `n=7` (`{1,x,y}`) and `n=6` (`{1,x,i}`) to separate true basis/Wilkie laws from timeout artifacts.
- **Smallest useful experiment:** Port `eml/ruler.py`'s saturation to `egglog`/Rust on `rules_n7_xy.json` at `10×` node/step cap; build the read-only unified proof manifest (`FEEDBACK_AUDIT.md`) and replay `proof_synthesizer.py` on held-out `n=7` conjectures.
- **Baseline / Metric / Pass-Stop:** Baseline: Python `ruler.py` (`3,107/3,269` timeouts) and legacy `LemmaIndex`. Pass: `≥ 90%` clean `n=7` saturation and `≥ +15%` unique audited Lean proofs within fixed wall-clock.
- **Cost & Priority:** `$0` local · **High**.

### A4. General Exact-Domain Sector Solver, `K(z)`/`eq_of_exp_eq` Lean Pack, and Branch-Symmetric `eml_sym`
- **Original source:** [FUTURE.md](../../FUTURE.md#L167-L191), [DISCOVERIES.md](../../DISCOVERIES.md) (§D.3, §D.5.1), [exp8_symmetry_notes.md](../../experiments/exp8_symmetry_notes.md) (§5.1, §5.4).
- **Strongest follow-up evidence:** [sectors.py](../../eml/sectors.py) + [Sectors.lean](../../lean/EML/Sectors.lean) solved one log-lift schema (`sin 1 - π ≤ Arg x < π`); [STAIRCASE_LAW_ENGINE.md](STAIRCASE_LAW_ENGINE.md) proved `668/668` laws under **staircase** `Tree.evalR` (a different function), leaving flat `Tree.eval` guarded Lean rate at `35/116` on `{1,x,y}` and `412/1,173` on `{1,x,i}`. `eml_sym(a,b) = exp(a) - (Log b + Log_low b)/2` was never tested for completeness.
- **Missing decisive test:** General unwinding-normal-form sector extraction + Lean `eq_of_exp_eq_of_im_window` pushing flat guarded Lean proofs `> 90%`; completeness check of `eml_sym` with constant `1`.
- **Smallest useful experiment:** Add `eq_of_exp_eq_of_im_window` + `Complex.log_im` sign lemmas in `lean/EML/` and re-run `certify_laws.py` on the `81` real-line rules of [rules_n6_xy.json](../../laws/rules_n6_xy.json); run depth-≤6 enumeration on `eml_sym`.
- **Baseline / Metric / Pass-Stop:** Baseline: `35/116` (`30.2%`) guarded flat Lean rate on `rules_n6_xy.json`. Pass: `≥ 90%` (`≥ 105/116`) automatic flat guarded proofs; stop if `< 60%`.
- **Cost & Priority:** `$0` local · **Medium**.

### A5. Extended Language Operators (`@` Apply, `fix` Macros, `Γ`/`ζ`/`θ` Rewrite Rules, Floor `n!`, Gadget-Aware `d/dx`, Recurrence Selection)
- **Original source:** [FUTURE.md](../../FUTURE.md#L64-L99), [DISCOVERIES.md](../../DISCOVERIES.md) (§D.1), [HANDOFF.md](../../HANDOFF.md#L747-L765).
- **Strongest follow-up evidence:** Standalone pieces exist ([apply.py](../../eml/apply.py), [Programs.lean](../../lean/EML/Programs.lean), [rational.py](../../eml/rational.py), [LadderGamma.lean](../../lean/EML/LadderGamma.lean)), but none were combined into a 4-token+`@`/`fix` corpus, nor were `Γ`/`ζ`/`θ` functional equations added to `ruler.py`, nor Stirling/Lanczos vs Euler `Γ` recurrence curves measured.
- **Missing decisive test:** Whether `@` macros or `Γ` functional-equation rewrites compress real Fungrim / special-function targets beyond flat circuits.
- **Smallest useful experiment:** Add 4 Lean-proved `Γ` functional equations (shift, reflection, duplication, `Γ(1/2)=√π`) to `eml/ruler.py` with high `Γ` cost and measure new `Γ`-free extractions on the 243 Fungrim `Γ`/`ζ`/`θ` entries.
- **Baseline / Metric / Pass-Stop:** Baseline: current Fungrim compiler (`678/2,230` compiled, `0` `Γ`-elimination rewrites). Pass: `≥ 20` new certified `Γ`-free extractions; stop if `< 5`.
- **Cost & Priority:** `$0` local · **Low**.

### A6. Lean AST-Level `F16` Compiler Soundness, Full Khovanskii Pfaffian Chains & Exception-Free Real Gadgets (`W1`)
- **Original source:** [HANDOFF.md](../../HANDOFF.md#L386), [FUTURE.md](../../FUTURE.md#L66-L71), [CATEGORY_THEORY_AND_ALGEBRAS.md](../CATEGORY_THEORY_AND_ALGEBRAS.md) (Prop. 4.3.1, `W1`).
- **Strongest follow-up evidence:** [F16.lean](../../lean/EML/F16.lean) proves 15 pointwise identities only (no recursive `compile_f16_sound` over `Tree`); [Khovanskii.lean](../../lean/EML/Khovanskii.lean) proves Rolle + 1-zero exp lemma (not the 6 Pfaffian chains in [khovanskii.py](../../eml/khovanskii.py)); [ForAll.lean](../../lean/EML/ForAll.lean) proves value-level `pi1_iff_identity` only.
- **Missing decisive test:** Recursive AST soundness proof in Lean + discharging or refuting Hypothesis (H) of Prop. 4.3.1.
- **Smallest useful experiment:** Prove `compile_f16_sound` in `lean/EML/F16.lean` and 1 Pfaffian ODE zero-bound (`tanh`) in `lean/EML/Khovanskii.lean`.
- **Baseline / Metric / Pass-Stop:** Binary Lean kernel pass (`lake build` + `AxiomAudit.lean`, `0 sorry`, standard axioms).
- **Cost & Priority:** `$0` local · **Low–Medium**.

### A7. Exact-Integer `eval_7b.Runner` Cal-NLL `alpha` Selector & Centered `FP8-E4M3` GSM8K Control
- **Original source:** [LOG8_7B_GAPS_RESOLUTION.md](LOG8_7B_GAPS_RESOLUTION.md) (§2 caveat #3, §4.2).
- **Strongest follow-up evidence:** Float `quant_hooks` cal-NLL `alpha` selector failed on both 7B/8B models (`Qwen α*=0.0`, `Llama α*=0.5`, see `D13`), and uncentered `FP8-E4M3` scored `0/300` on Qwen GSM8K even under FP32 attention. Neither exact-integer `eval_7b.Runner` cal-NLL selection nor `k - k[0]`-centered `FP8-E4M3` GSM8K has run.
- **Missing decisive test:** Does exact-integer cal-NLL select `Qwen α* > 0` and `Llama α* = 0` strictly on calibration data? Does `k - k[0]` rescue `FP8-E4M3` on Qwen GSM8K-300?
- **Smallest useful experiment:** Run 4-point `alpha ∈ {0, 0.25, 0.5, 0.75}` inside exact-integer `eval_7b.Runner` on `calibration_v1` (32 docs) + score selected `α*` on `fresh_v2`; run `FP8-E4M3 + center8` on `gsm8k_300_v2`.
- **Baseline / Metric / Pass-Stop:** Baseline: unsmoothed `Log8-center8` (`251/300` GSM8K) and working `BF16` (`250/300`). Pass for selector: selects `Qwen α*>0`, `Llama α*=0` with `fresh_v2` CI `< 0` vs `center8`; for FP8: reports fair centered FP8 GSM8K accuracy.
- **Cost & Priority:** `~$2–$5` H100 *(needs approval)* · **High**.

### A8. Compiler-to-Search Cost-Labeled Law Proposer & Level-ID Hardware Stall Attribution
- **Original source:** [FEEDBACK_AUDIT.md](../FEEDBACK_AUDIT.md#L77-L80), [TOOL_ROUTES.tsv](../TOOL_ROUTES.tsv) (`champion`, `verified-rewrites`).
- **Strongest follow-up evidence:** [VERIFIED_REWRITES.md](VERIFIED_REWRITES.md) and [HARDWARE_FEEDBACK.md](HARDWARE_FEEDBACK.md) close local compile-time loops, but no measured DAG-speedup cost label feeds back to `eml/law_proposer.py`, and [champion_v2_afi/vectors.py](../../hardware/eml_fpga/champion_v2_afi/vectors.py#L70) drops DAG level IDs before simulation traces.
- **Missing decisive test:** Whether weighting proposer targets by measured joint-DAG gate/depth savings produces more compiler-useful rules, and whether `objective="width=W"` lowers real CXXRTL stall cycles.
- **Smallest useful experiment:** Carry level IDs into `champion_v2_afi` traces and benchmark `verified_rewrites(objective="width=W")` on [wavefront_programs.json](../../hardware/eml_fpga/fixtures/wavefront_programs.json).
- **Baseline / Metric / Pass-Stop:** Baseline: unrewritten CXXRTL cycle count. Pass: `≥ 5%` cycle reduction at bit-exact parity; stop if `< 2%`.
- **Cost & Priority:** `$0` local · **Low**.

### A9. Volumetric `Mode 0` Beer–Lambert Amdahl Profile & Real-Partner Dynamic Opposing-Scale Trace
- **Original source:** [R3_1B_OPTIMIZATION_AND_APPLICATIONS_DEBATE.md](R3_1B_OPTIMIZATION_AND_APPLICATIONS_DEBATE.md) (§4 #6–#7, §5), [R3_GRAPHICS_WAVE_OPTICS_KILLTEST.md](R3_GRAPHICS_WAVE_OPTICS_KILLTEST.md) (Kernel 4).
- **Strongest follow-up evidence:** Bit-exact Kernel 4 showed 8-bit `Mode 0` Beer–Lambert (`2.47%` L2) beat linear `FP16` (`5.36%`) **but** lost to `FP16 log-sum + exp` (`1.58%`), and full-frame Amdahl share (ray sort + intersection + shading) was never measured. Dynamic opposing-scale `R3 Q14` (`6.25×–13.88×` over grouped INT8) has only Codex's synthetic trace, no real partner trace.
- **Missing decisive test:** Full-frame 3DGS/NeRF Amdahl share of transmittance integration vs sorting/rasterization, compared against `FP16 log-sum`.
- **Smallest useful experiment:** Profile one real 3DGS/NeRF scene to measure exact frame energy/time fraction $f_{\text{trans}}$ in Beer–Lambert transmittance and compute the Amdahl ceiling.
- **Baseline / Metric / Pass-Stop:** Baseline: `FP16` and `FP16 log-sum` 3DGS compositing. Pass: `≥ 15%` full-frame energy saving at `≤ 0.2 dB` PSNR loss; stop if `< 5%`.
- **Cost & Priority:** `$0` local · **Low**.

### A10. Unbuilt Architecture Sketches: Byte-Patch / BLT Global Patching, Fact-Table Multi-Format Curriculum, Real DeepSeek V4.1 Checkpoint Audit, Current-Mode Analog Front-End, and 7 nm / 8-Card Projections
- **Original source:** [LM_LEVERAGE.md](LM_LEVERAGE.md#L42), [TEACHING_TRANSFER.md](TEACHING_TRANSFER.md#L76-L82), [INFERENCE_ROADMAP.md](INFERENCE_ROADMAP.md#L49), [eml-translinear-analog/README.md](../../EML-based%20Products/eml-translinear-analog/README.md#L204-L207), [FINAL_FPGA_DEBATE_AND_SCALABILITY_REPORT.md](../../hardware/eml_fpga/FINAL_FPGA_DEBATE_AND_SCALABILITY_REPORT.md) (§4).
- **Strongest follow-up evidence:** Only tiny proxies ran (4-seed MLP dynamic-patch pilot in [SELECTIVE_CONTEXT.md](SELECTIVE_CONTEXT.md) §C; synthetic random-weight [V41_DEEPSEEK_EML.md](V41_DEEPSEEK_EML.md); voltage-mode translinear MNA).
- **Missing decisive test:** End-to-end matched-control benchmark for each (e.g., 1-expert + router quantization audit on a real open MoE checkpoint).
- **Smallest useful experiment:** Run a 1-expert + routing-trace `R2 Log8` / `W4-Log4-g32` vs `INT8`/`FP8` audit on a real open MoE checkpoint (`DeepSeek-V2-Lite` / `V4.1`).
- **Baseline / Metric / Pass-Stop:** Baseline: `BF16` + `INT8`/`FP8`. Pass: `≥ 95%` top-$k$ expert routing agreement and `ΔNLL ≤ +0.02`; stop if routing collapses.
- **Cost & Priority:** `$0–$10` GPU *(needs approval)* · **Low**.

---

## 4. Section B — Weakly Tested / Toy Demos / Inadequate Experiments

### B1. Native EML Language Models, Scaling Laws & Memory / Reasoning Stack (Campaigns I–IV, `100M` Assistant, `EML-LM v2`, `LocalLM`, Readers, Adaptive Head, `MarkdownMemory`)
- **Original source:** [experiments/eml_lm_scaling/](../../experiments/eml_lm_scaling/), [run_exp1_continuous_eml_lm_v2.py](../../experiments/run_exp1_continuous_eml_lm_v2.py), [RUNPOD_10USD_CAMPAIGN_REPORT.md](../../experiments/RUNPOD_10USD_CAMPAIGN_REPORT.md), [EML_CHAT.md](EML_CHAT.md), [LM_LEVERAGE.md](LM_LEVERAGE.md), [LOCAL_FIVE.md](LOCAL_FIVE.md), [JOINT_LOCAL.md](JOINT_LOCAL.md), [TEACHING_TRANSFER.md](TEACHING_TRANSFER.md), [SELECTIVE_CONTEXT.md](SELECTIVE_CONTEXT.md), [MEMORY_READER.md](MEMORY_READER.md), [PARALLEL_MEMORY.md](PARALLEL_MEMORY.md), [RECURRENT_MEMORY.md](RECURRENT_MEMORY.md), [ADAPTIVE_VERDICT.md](ADAPTIVE_VERDICT.md).
- **Strongest follow-up evidence:**
  - *100M assistant & B3 scaling:* 1 seed, confounded split hashes (`1.1213` vs `0.9130`), data-starved (`D ≤ 1.05M`), `4,359/4,800` SFT rows overlapped pretraining inputs, greets `"hi"` with an EML definition (`EML_CHAT.md`), fails binding (`5/48`), and loses at 25k params to an LR-scheduled Transformer (`2.5126` vs `2.4257`).
  - *Continuous `EML-LM v2`:* 1 seed (`20261213`), 22-char synthetic binding alphabet (`c8;a3;?c8;`); `tropical2` `90.24%` vs dense `21.32%` was never replicated across seeds or prose.
  - *Memory/adaptive/readout pilots:* `12k–1.6M` CPU pilots on synthetic uppercase-key filler tasks. `ADAPTIVE_VERDICT.md` failed prose (`1–5/50`), counting (`0/50`), and 2-object disambiguation (`0/50`); `SELECTIVE_CONTEXT.md` collapsed (`0/54` at 1M noisy bytes); `MEMORY_READER.md` has provable pre-key blindness (`ignore A=3 ... accept A=8`); `readout_recovery.py` (4 seeds, 166k) leaned heavily on seed 7; `LogMuP_ExactAttention_LM` was never scaled; `MarkdownMemory` is a 2-transfer plaintext demo.
- **Missing decisive test:** Decontaminated, multi-seed, equal-compute/equal-LR comparison of `LogMuP_ExactAttention_LM` + full-width readout vs `StandardTransformerLM` on real prose + held-out binding templates.
- **Smallest useful experiment:** 3-seed `10M–25M` decontaminated WikiText/SimpleStories run (`ctx=512`, `D=20M` bytes, val-tuned LR per arm).
- **Baseline / Metric / Pass-Stop:** Baseline: LR-tuned `StandardTransformerLM`. Metric: sealed test bits/byte + held-out binding accuracy. Pass: within `≤ +1%` test NLL across 3/3 seeds; stop native-LM training if `> +3%` worse.
- **Cost & Priority:** `~$5–$15` GPU *(needs approval)* · **Low** *(superseded in priority by pretrained 7B/8B `R2` and [Wave Direction](WAVE_DIRECTION.md))*.

### B2. 360-JEPA Panoramic Vision, ViT-L Transfer & EML-JEPA Robot MPC
- **Original source:** [JEPA_2_0_360_REPORT.md](../../experiments/jepa_2_0/JEPA_2_0_360_REPORT.md), [VITL_TRANSFER.md](../../experiments/jepa_2_0/VITL_TRANSFER.md), [PHOTO_AND_FPGA.md](../../experiments/jepa_2_0/PHOTO_AND_FPGA.md), [F2_PROJECTION.md](../../experiments/jepa_2_0/F2_PROJECTION.md), [run_exp2_jepa_stochastic_mpc_v2.py](../../experiments/run_exp2_jepa_stochastic_mpc_v2.py).
- **Strongest follow-up evidence:** `360-JEPA` (`6,128` params, 1 seed `591`, 24 held-out Poly Haven photos) yielded `+0.58°` vs Dense with 95% CI `[-1.26°, +2.42°]` (inconclusive); `ViT-L` transfer (2 seeds, CPU synthetic) had depth/mIoU CIs spanning zero; `F2_PROJECTION.md` replayed 1 ERP projection in CXXRTL (`720,924` cycles) and extrapolated `12–364` lanes analytically without Vivado/board runs. `JEPA Robot MPC v2` got `50/50` in one 2D synthetic box reusing 10 seeds across 5 conditions, timed only 2 GPU rollouts (`7.47–7.76 ms`), with no standard MPPI/CEM/iLQR baseline and no MuJoCo/real robot.
- **Missing decisive test:** Multi-seed `≥ 100`-scene panorama benchmark for vision; matched-baseline MuJoCo/Isaac benchmark (EML-JEPA vs FP32 MPPI/CEM) across fresh seeds for control.
- **Smallest useful experiment:** 5-seed EML vs Dense retrieval on `≥ 100` held-out panoramas, or 30-seed MuJoCo obstacle navigation comparing EML-JEPA MPC vs FP32 MPPI.
- **Baseline / Metric / Pass-Stop:** Baseline: matched Dense encoder / FP32 MPPI. Pass: 95% CI strictly favors EML with `≥ 10%` accuracy or energy gain; stop if CI spans zero.
- **Cost & Priority:** `$0` local (or `~$5` GPU) · **Low**.

### B3. Universal Tokenization / Cross-Modal Alignment Prototype
- **Original source:** [universal_tokenization/HANDOFF.md](../../universal_tokenization/HANDOFF.md), [BENCHMARK_RESULTS.md](../../universal_tokenization/BENCHMARK_RESULTS.md), [core.py](../../universal_tokenization/core.py), [row_probe.sv](../../universal_tokenization/row_probe.sv).
- **Strongest follow-up evidence:** Isolated NumPy prototype on a 256-state synthetic grid (`128` distinct images → `50%` exact ceiling, `16` distinct audio clips); local descriptor was redesigned *after* observing `shape = 0%` on Arm D; `integration.py` ran a 1-seed probe; `row_probe.sv` checks address packing only.
- **Missing decisive test:** Held-out varied/natural multimodal benchmark (occlusion, jitter, paraphrased text) with pre-registered descriptor vs Procrustes/Ridge/InfoNCE adapters.
- **Smallest useful experiment:** Freeze a varied dataset (per `universal_tokenization/HANDOFF.md` item 2) and run 5-fold paired retrieval vs Procrustes + InfoNCE at `8/32/64/192` anchors.
- **Baseline / Metric / Pass-Stop:** Baseline: Procrustes + InfoNCE at equal anchor count. Pass: `≥ +5 pp` R@1 over best baseline across `≥ 3` folds; stop if tied/worse.
- **Cost & Priority:** `$0` local · **Low**.

### B4. Infinity Information Algebra & Depth-4 Branch-Aware EML Context Search
- **Original source:** [infinity_algebra/README.md](../../infinity_algebra/README.md), [EML_CONTEXTS.md](../../infinity_algebra/EML_CONTEXTS.md), [NOVELTY_ASSESSMENT.md](../../infinity_algebra/NOVELTY_ASSESSMENT.md), [BoundedEML.lean](../../infinity_algebra/BoundedEML.lean).
- **Strongest follow-up evidence:** Exhaustive search over `15,764` trees up to depth 4 + partial Lean bounds + `sphere.html`. Two-node separation theorem relies on arbitrary pair-specific continuous parameter leaves (not fixed `{1, x}` alphabet); no literature priority check vs Flenner/Viro/van der Hoeven and no integration into `eml/` evaluator tests.
- **Missing decisive test:** Whether exporting `infinity_algebra` branch-cut witnesses catches real bugs in `eml/exact_eval.py` or `eml/covering.py`.
- **Smallest useful experiment:** Export all 20 lifted vs 16 principal collision groups from `infinity_algebra/eml_review.json` into a regression test against `eml/exact_eval.py` and `eml/covering.py`.
- **Baseline / Metric / Pass-Stop:** Baseline: `tests/test_covering.py` & `tests/test_laws.py`. Pass: `≥ 1` real evaluator edge case fixed (or archive cleanly as verified theory note if `0`).
- **Cost & Priority:** `$0` local · **Low**.

### B5. 7B/8B `W4-Log4-g32` & Qwen GSM8K-300 Float-Hook-to-Exact-Integer Gap (plus `R1_REASONING` Position Bias)
- **Original source:** [R2_7B_LOG4_HELDOUT.md](R2_7B_LOG4_HELDOUT.md) (§Scope & Caveats), [LOG8_7B_GAPS_RESOLUTION.md](LOG8_7B_GAPS_RESOLUTION.md) (§2 caveat #1), [R1_REASONING.md](R1_REASONING.md).
- **Strongest follow-up evidence:**
  - `R2_7B_LOG4_HELDOUT.md` passed `PASS_LOG4_G32_FOR_7B` on `Llama-3.1-8B` and `Qwen2.5-7B` (`-0.0428` / `-0.0291` PTQ and `-0.0125` / `-0.0254` QAT vs `W4-INT4-g32`), **but** used floating-point fake-quant hooks on the 7 linear projections only (not exact integer `eval_7b.Runner` attention/norm/SwiGLU/accumulators, and no GSM8K generation test).
  - `LOG8_7B_GAPS_RESOLUTION.md` proved untrained `Log8-center8` (`251/300`) preserves working `BF16` (`250/300`) on Qwen GSM8K-300, **but** via float `working_quant_hooks` + FP32 attention rather than exact integer hardware `Block`.
  - Earlier `R1_REASONING.md` (96 templated forced-choice items on 1.5B) suffered severe position bias (`C` picked `4/96`), batch drift (`0.59` logit), and `Log8+A − INT8+A` CI spanning zero.
- **Missing decisive test:** Exact integer Q14/Q20 `eval_7b.Runner` evaluation of `W4-Log4-g32` (NLL on `fresh_v2` + generative GSM8K-300) and exact integer-block parity check on Qwen GSM8K-300.
- **Smallest useful experiment:** Wire `W4-Log4-g32` + `W4-INT4-g32` into exact-integer CUDA/C++ `eval_7b.Runner` and score `fresh_v2` (`96` docs) + `gsm8k_300_v2` on `Llama-3.1-8B` and `Qwen2.5-7B`.
- **Baseline / Metric / Pass-Stop:** Baseline: exact-integer `W4-INT4-g32`, `W8-Log8-center8`, working `BF16`. Metric: paired ΔNLL (95% CI) + paired GSM8K accuracy (McNemar `p`). Pass: `W4-Log4-g32` beats `W4-INT4-g32` (CI `< 0`) and stays within `≤ 2 pp` of `BF16` on GSM8K; stop 4-bit hardware investment if integer-block drift breaks it.
- **Cost & Priority:** `~$5–$15` H100 *(needs approval)* · **High**.

### B6. Pre-Registered `Decoder + Ranker (alpha = 0)` at Size 10 & Diffusion / DAG Formula Hunter (`exp10`, `exp33`, `exp36`)
- **Original source:** [DECODER_RANKER_ALPHA0_EVAL.md](DECODER_RANKER_ALPHA0_EVAL.md), [exp9_scale_g10_t512x8_summary.json](../../experiments/exp9_scale_g10_t512x8_summary.json), [exp33_size_diffusion_summary.json](../../experiments/exp33_size_diffusion_summary.json), [exp36_dag_formula_hunter_summary.json](../../experiments/exp36_dag_formula_hunter_summary.json), [docs/audit_2026_12_17/README.md](../audit_2026_12_17/README.md) (§3).
- **Strongest follow-up evidence:** Historical RunPod `25.8M` `TDecoder` (`<=9`-trained, 1 seed) lost fairly at val-selected `alpha=4` (`median 262 vs 132`) and only beat median post-hoc at `alpha=0` (`60 vs 132`, while still losing mean `1995 vs 1361`, p90, and solved rate `81.4% vs 93.4%`). The Dec 25 local `$0` pre-registered `alpha=0` rerun used under-sized `<=8`-trained local checkpoints (`659k`/`958k`) which scored `0.0%` vs `ranker_all` `81.3%`. `exp33` (`n=120`) and `exp36` (`n=50`, `tol=1e-6` probe-only, median `6` over only the `13/50` successes) never ran Arb/Lean verification or open size-gap targets (`-x, i, π`).
- **Missing decisive test:** Scale-matched 3-seed GPU `<=9`-trained `TDecoder` + `u8` ranker evaluated with pre-registered `alpha=0` on fresh disjoint size-10 classes (solved rate, median, mean, p90, AND wall-clock time).
- **Smallest useful experiment:** Run `experiments/decoder_ranker_alpha0/run_alpha0_eval.py --device cuda` with 3 fresh seeds of `<=9`-trained GPU `TDecoder` + `u8` ranker on the `150` disjoint size-10 classes.
- **Baseline / Metric / Pass-Stop:** Baseline: `ranker_all` (query-only & streaming) and raw decoder. Pass: beats `ranker_all` on median candidates AND streaming wall-clock across 3/3 seeds with `≥ 85%` solved; stop if `ranker_all` still dominates mean/solved/time.
- **Cost & Priority:** `~$8–$15` GPU *(needs approval)* · **Medium**.

### B7. AWS F2 `B=4` + `R1_ROM_ROPE_CACHE` (Committed Evidence Is Simulation-Only, Uncalibrated DDR Model)
- **Original source:** [R1_F2_ROPE_CACHE_AND_B4_SIM.md](R1_F2_ROPE_CACHE_AND_B4_SIM.md), [F2_PER_USER_BREAKDOWN.md](F2_PER_USER_BREAKDOWN.md), [R1_F2_B4_PREP.md](R1_F2_B4_PREP.md).
- **Strongest follow-up evidence:** Committed `$0` Verilator ATG verified bit-exact golden tokens across all 4 distinct contexts (`c0..c3`), fixed `KV_CAP=32768` and `control.svh` `R1_BATCH4` reset guard, and showed `-84.43%` DDR4 `constant_lines` (`950,604 → 148,044`), simulating `192.6 ms` under an uncalibrated 37-cycle DDR4 model. Committed evidence does not yet include Vivado 2025.2 VU47P P&R, LUTRAM packing, timing closure, or physical `f2.6xlarge` runs.
- **Missing decisive test:** Vivado 2025.2 VU47P P&R + physical `f2.6xlarge` 3/3-reload verification of `B=2 + R1_ROM_ROPE_CACHE` and `B=4 + R1_ROM_ROPE_CACHE` (including post-launch hardware `DDR0` read-count proof), compared against matched-batch RTX 4090.
- **Smallest useful experiment:** Close Vivado 2025.2 VU47P timing on `B=2 + R1_ROM_ROPE_CACHE` (and `B=4` with closure pass) and verify on `f2.6xlarge` (`3/3` fresh reloads).
- **Baseline / Metric / Pass-Stop:** Baseline: physical `B=2` URAM (`335.676 ms`, `agfi-047528b7765ee181a`) and matched-batch RTX 4090. Pass: `WNS ≥ 0`, `0` R1 CDCs, `0` R1 DSPs, status `0x2f`, exact `-84.43%` hardware `DDR0` read drop, `launch_to_done_ms ≤ 210 ms` (`B=2`).
- **Cost & Priority:** `~$5–$15` AWS *(needs approval)* · **High**.

### B8. R2 Silicon Prototypes Incomplete for Signoff: IHP 130 nm SRAM Prototype (Shot 4), 45 nm `64×4` 29-bit Re-Route, & Multi-Chip Analytic Fabric
- **Original source:** [R2_IHP_FOUNDRY_SRAM_TILE.md](R2_IHP_FOUNDRY_SRAM_TILE.md), [CLAUDE_AUDIT_R2_SHOTS_AND_SPACEX.md](CLAUDE_AUDIT_R2_SHOTS_AND_SPACEX.md) (§3.3), [R2_SRAM_PHYSICAL_PNR.md](R2_SRAM_PHYSICAL_PNR.md), [R2_ACCUM_AND_ADDER_TREE_STUDY.md](R2_ACCUM_AND_ADDER_TREE_STUDY.md) (§5), [R2_MULTI_CHIP_FABRIC.md](R2_MULTI_CHIP_FABRIC.md).
- **Strongest follow-up evidence:**
  - *Shot 4 (IHP 130 nm SRAM tile):* Downgraded to routing prototype — unpowered macros (`VDD=NULL`), `134` cap/slew/fanout violations, `6` Metal4 DRCs (`4` shorts), unchecked Log4 parity, zero-delay `10.77 pJ/MAC`.
  - *45 nm `64×4` SRAM tile:* `0` DRC, `159.19 MHz`, `1` residual max-cap violation, zero-delay VCD only; newly adopted 29-bit accumulator/capture/drain narrowing (`-1,600` FFs, `-9.31%`) verified physically only on 16-PE tiles, not re-routed on `64×4`.
  - *R2 Multi-Chip Fabric:* Analytic simulator (`simulator.py`) + 1 layer (`layer 14`) CPU Q10 partition-invariance check (`verify_sharded.py`); Q10 product NLL and MoE collective startup unmeasured.
- **Missing decisive test:** Powered-PDN, `0`-DRC, `0`-electrical-violation, Log4+Log8-verified, SDF-annotated IHP 130 nm tile; `64×4` 45 nm tile re-routed with 29-bit widths + SDF glitch power; 7B/8B Q10 product quality check.
- **Smallest useful experiment:** (1) Repair `pnr_ihp_sram.tcl` (PDN grid, SRAM buffers, shift `u_sram_bank0`, Log4+Log8 parity, SPEF + SDF power) locally in Docker; (2) apply 29-bit narrowing to [sram_top.sv](../../hardware/r2_tile/sram_top.sv) and re-run 16-macro P&R + SDF power.
- **Baseline / Metric / Pass-Stop:** Baseline: [R2_SRAM_PHYSICAL_PNR.json](R2_SRAM_PHYSICAL_PNR.json) (`159.19 MHz`, `1` cap viol) and Shot 4 (`6` DRCs, `134` elec viols). Pass: `0` DRC, `0` electrical violations, 100% PDN, bit-exact Log8+Log4 parity, measured SDF pJ/MAC.
- **Cost & Priority:** `$0` local Docker · **High**.

### B9. Quantized Rewrite Tradeoff Study (`quant_rewrite_study`), `mining-feedback`, and `hardware-feedback`
- **Original source:** [CODEX_QUANT_REWRITE_REPORT.md](../../experiments/quant_rewrite_study/CODEX_QUANT_REWRITE_REPORT.md), [MINING_FEEDBACK.md](MINING_FEEDBACK.md), [HARDWARE_FEEDBACK.md](HARDWARE_FEEDBACK.md).
- **Strongest follow-up evidence:**
  - `quant_rewrite_study`: Synthetic `32×32` uniform/spike matrices & 5 scalar rules in float64 with zero-delay gate-proportional cost (no Q14 accumulator, no real LLM activations, no online drift detector).
  - `mining-feedback`: Synthetic arithmetic sources lifted cost-0 solves `14 → 18/32`, but real compiler fixtures added **`0`** solves (`14→14`, `29→29`), runtime was unmeasured, and higher budget already solves `32/32`.
  - `hardware-feedback`: Measured 15 tiny regression programs on one Radeon NAVI14; rejected the smaller joint graph at 1,024 points due to 2 shifted discovery keys; no end-to-end discovery wall-clock benchmark.
- **Missing decisive test:** Real LLM activation rewrite selector (Q14 integer + drift guard); `mining-feedback` across genuinely disjoint held-out formula families with wall-clock timing; `hardware-feedback` end-to-end discovery timing.
- **Smallest useful experiment:** Run `mining_feedback` mining from physics Lagrangians and evaluating on unseen differential/special-function targets at fixed wall-clock.
- **Baseline / Metric / Pass-Stop:** Baseline: `Layer2GpuMitmDecoder` without mined kernels at equal wall-clock. Pass: `≥ +15%` held-out solves/second; stop if `≤ 0%`.
- **Cost & Priority:** `$0` local · **Low–Medium**.

### B10. DeepSeek V4.1 Flash Toy-Scale Parity (`V41_DEEPSEEK_EML.md`)
- **Original source:** [V41_DEEPSEEK_EML.md](V41_DEEPSEEK_EML.md), [v41_reference.py](../../experiments/eml_lm_scaling/v41_reference.py), [v41_atomic.py](../../experiments/eml_lm_scaling/v41_atomic.py).
- **Strongest follow-up evidence:** Two random seeds on a synthetic toy model (`width=32, 6 layers, vocab=48`, 13 tokens) agreed to `1.27e-14` in float64 signed-log (plus 5 isolated atomic Arb examples). No pretrained weights, no integer `Log8`/`Log4` quantization, no hardware cost, and shared control flow could hide shared transcription bugs.
- **Missing decisive test:** Differential parity vs official HF checkpoint under integer `Log8`/`Log4`.
- **Smallest useful experiment:** 1-layer / 1-expert parity & Log8 quantization audit against official Hugging Face `DeepSeek-V2-Lite` or `DeepSeek-V4.1`.
- **Baseline / Metric / Pass-Stop:** Official FP32/BF16 reference. Pass: `ΔNLL ≤ +0.02` and `≥ 95%` router-index match.
- **Cost & Priority:** `$0–$5` GPU · **Low**.

### B11. Standalone Hardware / Compiler / Physics Demos (`R1_RELOAD`, `integrated_b1_b2`, `romless_lane`, `emlc_jump_rtl`, `wave_*`, `argon_*`, `transformer_circuits`, `white_hole_torus.html`, `R3_GRAPHICS_WAVE_OPTICS`)
- **Original source:** [R1_RELOAD.md](R1_RELOAD.md), [integrated_b1_b2/README.md](../../hardware/eml_training/integrated_b1_b2/README.md), [romless_lane/README.md](../../experiments/romless_lane/README.md), [emlc_jump_rtl.md](../../experiments/emlc_jump_rtl.md), [wave_chain.py](../../experiments/wave_chain.py), [wave_phase_eml.py](../../experiments/wave_phase_eml.py), [nonlinear_wave_eml.py](../../experiments/nonlinear_wave_eml.py), [argon_resident/README.md](../../experiments/argon_resident/README.md), [argon_trajectory/README.md](../../experiments/argon_trajectory/README.md), [transformer_circuits.py](../../experiments/transformer_circuits.py), [white_hole_torus.html](../../experiments/white_hole_torus.html), [R3_GRAPHICS_WAVE_OPTICS_KILLTEST.md](R3_GRAPHICS_WAVE_OPTICS_KILLTEST.md).
- **Strongest follow-up evidence:**
  - `R1_RELOAD`: simulation-only (`1.08%–2.94%`; `28.56%` only on forced stall), no routed timing or real loader availability.
  - `integrated_b1_b2`: 16-step scalar 2-tile chain in CXXRTL; missed 250 MHz VU47P timing (`114.97 MHz`, `-4.698 ns`); no real Transformer layer or physical F2 board.
  - `romless_lane`: OOC Xilinx 7-series map only — removed 6 BRAM18s at the cost of `13 → 127` DSP48E1s (`9.8×` more multipliers) and `+24%` LUTs, no routed clock.
  - `emlc_jump_rtl`: exhaustive binary32 check at `n=4096` + 1 simulated 64-thread warp (`435` vs `563` cycles) on external `eml-chip`; no physical timing/energy.
  - `wave_*` & `argon_*`: 64-particle ring / 108-atom Lennard–Jones box in Verilator + OOC Yosys (`218` DSP48E1, quadratic rebuild, no routed $F_{\max}$ or board run, host FFT/transfer excluded). *(Wave phase wrapping informs [WAVE_DIRECTION.md](WAVE_DIRECTION.md) §2.)*
  - `transformer_circuits.py`: `seq=2, d=2, d_ff=4` (`10,613` total-real gates, Arb only; no whole-block Lean proof).
  - `white_hole_torus.html`: 2D canvas coordinate toy of a static tapered Schwarzschild metric.
  - `R3_GRAPHICS_WAVE_OPTICS_KILLTEST.md`: synthetic bit-exact Python sims for Thin-Film (`PASS`) and 10b HDR (`CONDITIONAL`) with zero RTL or real-scene renderer benchmarks.
- **Missing decisive test:** Only `R1_RELOAD` (routed inside `R2` tile) and `integrated_b1_b2` (1 full Transformer projection training step with gradient generation + repacking) have downstream relevance.
- **Smallest useful experiment:** Toggle `EARLY_RELOAD=1` inside `hardware/r2_tile/run_sram_pnr.sh` and check routed `Fmax` + real overlap duty.
- **Baseline / Metric / Pass-Stop:** Baseline: `EARLY_RELOAD=0` routed `R2` tile. Pass: `≥ 5%` real token-cycle saving with `0` Fmax regression; stop if `< 2%` or timing degrades.
- **Cost & Priority:** `$0` local · **Low**.

### B12. Standalone Commercial Packages With Synthetic-Only or Incomplete External Validation (`EML-based Products/`)
- **Original source:** [COMMERCIAL_PORTFOLIO.md](../../EML-based%20Products/COMMERCIAL_PORTFOLIO.md), [eml-certify/PILOT.md](../../EML-based%20Products/eml-certify/PILOT.md), [eml-fast-bilinear/KILLTEST_PLAN.md](../../EML-based%20Products/eml-fast-bilinear/KILLTEST_PLAN.md), [eml-integrators/README.md](../../EML-based%20Products/eml-integrators/README.md), [eml-syzygy-sensor/README.md](../../EML-based%20Products/eml-syzygy-sensor/README.md), [eml-safety-foundry/README.md](../../EML-based%20Products/eml-safety-foundry/README.md), [eml-matter-phototherapy/README.md](../../EML-based%20Products/eml-matter-phototherapy/README.md), [eml-fhe-zk-accelerator/README.md](../../EML-based%20Products/eml-fhe-zk-accelerator/README.md), [eml-quant/README.md](../../EML-based%20Products/eml-quant/README.md), [eml-qec-scheduler/README.md](../../EML-based%20Products/eml-qec-scheduler/README.md), [eml-debate-ensemble/README.md](../../EML-based%20Products/eml-debate-ensemble/README.md).
- **Strongest follow-up evidence:**
  - `eml-certify`: Phase 0 stopped under Rule 2 `INSUFFICIENT_EVIDENCE` (`3/10` bug pairs, `1/5` controls in pure-Python/Triton elementwise activations); pilot kept both baseline kernels.
  - `eml-fast-bilinear`: All 13 kernels Lean-proved, **but** `KILLTEST_PLAN.md` Gate 1 (literature novelty vs Makarov 1986 22-mult commutative `3×3`) and Gate 2 (real end-to-end Circom/Arkworks/Halo2/FPGA Amdahl profile) remain unrun; C99 `int64_t` signed-overflow UB on full-range int32 inputs ([FUTURE.md](../../FUTURE.md#L195)).
  - `eml-integrators`: Verified accuracy wins on 8q TFIM (`8.84×`), 6q Heisenberg (`3.22×`), 10D Gaussian HMC (`9.88` ESS/1k grads), and `EML-FG6` Kepler `e=0.6`, **but** zero real external simulation workload wall-time-to-target proof.
  - `eml-syzygy-sensor`: 100% synthetic forward models; MRI has `40–120×` variance inflation vs oracle and collapses `< 20 dB`; GW needs SNR `≳ 1000`; zero real scanner/specimen data; SymPy+Arb only (no Lean, no literature novelty check).
  - `eml-safety-foundry`: 3 toy normalized formulas (`oncology`, `tokamak`, `descent`); lockstep core / `<100 ns` jitter / ECC-TMR unverified; no real plant/clinical validation.
  - `eml-matter-phototherapy`: Stylized mean-field rate theory & normalized phantom; zero experimental alloy/tissue data.
  - `eml-fhe-zk-accelerator`: Toy ring dims `N=256, 512` (128-bit security needs `N ≥ 32,768`), witness-check only (no Groth16/PLONK prover); Round-2 audit removed depth `8→5` and limb-count claims (surviving: `155→88` `ct_mul`, `156→89` R1CS, `1.63×` toy CKKS wall-clock).
  - `eml-quant` (parked): Synthetic market/Heston/HMC only; no live order-book data.
  - `eml-qec-scheduler` (parked): Standard Tomita–Svore staggered schedule on Stim depolarizing noise; `q24` dropout collapses `d_eff = 7 → 3` (no superstabilizer synthesis like Google LUCI); no real QPU noise model.
  - `eml-debate-ensemble`: Only 3 constructed synthetic benchmarks; no blinded real-review error-detection or cost-benefit trial.
- **Missing decisive test:** External customer-owned workloads & real prover/kernel profiles (`eml-certify` v3 on C++/CUDA/reduction/block-FP8 kernels; `eml-fast-bilinear` Gate 1+2; `eml-integrators` partner wall-time-to-target).
- **Smallest useful experiment:** (1) Run `eml-fast-bilinear` Gate 1 desk check + Gate 2 real Circom/Arkworks profiler; (2) pre-register `eml-certify` v3 mining C++/CUDA/reduction/block-FP8 bugs in `vLLM`/`SGLang`/`Inductor`.
- **Baseline / Metric / Pass-Stop:** `eml-fast-bilinear`: `≥ 1.10×` end-to-end prover speedup; `eml-certify` v3: `≥ 10` real bug pairs caught beating `assert_close` + MPFR within `60 s/kernel`.
- **Cost & Priority:** `$0` local · **High** (`eml-certify` v3 & `eml-fast-bilinear` Gate 1–2; **Low** for remaining synthetic packages).

### B13. Exploratory Pure-Math, Cryptography, Emergence & Optimization Tangents (`secp256k1`, `erdos36`, `lefttosolve`, `emergence_script`, `exp8_rational_trees`/`root_fix`, `exp18`/`exp28` Quantum Queries, `quantum_eml_gate`, Open Minimal-Size Gaps, `exp30`–`exp32`)
- **Original source:** [discrete_log_results.md](../../experiments/discrete_log_results.md), [secp256k1_rho_benchmark.py](../../experiments/secp256k1_rho_benchmark.py), [erdos36/README.md](../../experiments/erdos36/README.md), [lefttosolve/README.md](../../experiments/lefttosolve/README.md), [FULL_RUN_DISCOVERY_AND_EMERGENCE.md](../FULL_RUN_DISCOVERY_AND_EMERGENCE.md) (§3), [DISCOVERIES.md](../../DISCOVERIES.md), [FUTURE.md](../../FUTURE.md#L43-L52), [exp8_symmetry_notes.md](../../experiments/exp8_symmetry_notes.md), [exp18_unnamed_quantum_summary.json](../../experiments/exp18_unnamed_quantum_summary.json), [exp28_super2x_quantum_speedups_summary.json](../../experiments/exp28_super2x_quantum_speedups_summary.json), [quantum_eml_gate.py](../../experiments/quantum_eml_gate.py), [HeldKarp43.lean](../../lean/EML/HeldKarp43.lean), [DalesZelazko.lean](../../lean/EML/DalesZelazko.lean), [HardyLittlewood.lean](../../lean/EML/HardyLittlewood.lean).
- **Strongest follow-up evidence:**
  - *`secp256k1` discrete log:* Toy curves (`p ≤ 16,693`, `2^34` interval); reproduces textbook 6-fold GLV symmetry (`2.05–2.48×`), zero improvement to `O(2^{126.56})` full-range exponent.
  - *`erdos36`:* Valid `1.79e-19` perturbation over Pang2026b using EML-evaluated softmax in 256-pair refinement; no baseline showing EML beats plain float/mpmath LSE.
  - *`lefttosolve`:* 27 local Lean proofs, 4 PRs, 2 statement PRs; targets preempted by competing PRs; paused/gitignored.
  - *`emergence_script` (Rung-5 autopoietic closure):* Stylized 4-variable toy ODE (`X, Y, V, E`) rolled out on Radeon Vulkan; uncalibrated to real systems.
  - *`exp8_rational_trees` / `exp8_root_fix`:* Lean-proved fixed points (`Ω, ln 2, 1/2, φ, √2`), but Banach contraction convergence unproved in Lean; `--lib 10 --max-fix 25` aborted on RAM; 82 cut-ambiguous / 199 failed refinements open.
  - *Quantum queries (`exp18`/`exp28`), QSVT Softmax & `quantum_eml_gate`:* Oracle-model small instances (`n ≤ 9`, 4-token `d=4` QSVT), no state-prep/block-encoding cost or QPU run; reversible oracle exhaustive at 10b only (`130k` Toffolis, no all-input proof).
  - *Open minimal-size/symmetry/conjecture gaps:* `−x ∈ [13,16]`, `i ∈ [20,33]`, `π ∈ [20,48]`, `Ω/γ/ζ(3)/G ≥ 20`, `SO(2) ∈ (6,39]`, `3×3` matmul `< 23`, `x^3=12` truncated lookup window, legacy FNV/float-Log in `eml/mitm.py`/`eml/spine.py`, 3 saturated `n≤6` symmetry images (`μ(law_21)`, `μ(law_24)`, `law_114[y:=1]`), and Exp 30–32 partial formalizations (`n≤15` sTSP, finite-codim Dales–Żelazko, `x+y≤50,000` HL2).
- **Missing decisive test:** Low-cost soundness hygiene fixes (`eml/mitm.py` → `eml.keys.value_keys` + `exact_eval`, closing `x^3=12` window, Lean Banach contraction for `omega_fixed`, resolving the 3 `n≤6` symmetry images).
- **Smallest useful experiment:** Port `eml/mitm.py` to `eml.keys.value_keys` + `exact_eval`, re-verify `x^3 = 12` with zero window overflows, and prove Banach contraction on `[0.5, 0.6]` for `omega_fixed` in `lean/EML/Rational.lean`.
- **Baseline / Metric / Pass-Stop:** Baseline: `exp7_bounds_summary.json` (1 overflow) and `Rational.lean`. Pass: `0` window overflows + `0 sorry` Lean contraction proof.
- **Cost & Priority:** `$0` local · **Low**.

---

## 5. Section C — Blocked Ideas

### C1. Whole-Board AWS F2 Energy per Token vs Matched-Batch GPU
- **Original source:** [OPEN_GAPS_2026_12_25.md](OPEN_GAPS_2026_12_25.md) (Item 7), [R1_DIRECT32_LOG8_V2_B2.md](R1_DIRECT32_LOG8_V2_B2.md), [R1_DIRECT32_LOG8_V2.md](R1_DIRECT32_LOG8_V2.md).
- **Blocker (AWS Guest Telemetry + One-Shot RTL):** AWS F2 `fpga-describe-local-image -M` exposes **only the `Vccint` core rail in integer watts** (`last/avg/max`, omitting HBM2, DDR4, VRM, PCIe, and host power), and the current `atg.sv`/`smoke.sv` runs a 2-decision-per-context one-shot burst (plus `board.sh` sampled `-M` before launch). Whole-board J/token cannot be measured on an AWS F2 guest and must never be compared against `nvidia-smi` board power.
- **Strongest follow-up evidence:** Physical `B=1` (`10 W` Vccint, `244.4 ms`) and `B=2` (`9 W` Vccint, `335.7 ms`) runs are verified, with explicit disclosure that lower whole-board energy than a GPU is unproved.
- **Missing decisive test:** Sustained multi-hundred-token decode with a real wall/shunt board power meter on an owned FPGA card (e.g., Alveo/VU47P/Versal) vs `nvidia-smi`/wall-meter GPU at matched `B=1, 2, 4`.
- **Smallest useful experiment:** Add OCL `decisions` register + relaunch/reset to `atg.sv` for sustained decode on an owned FPGA dev kit with PCIe/aux shunt telemetry (or bound `Vccint`-only sustained decode honestly on F2 while documenting the missing rails).
- **Baseline / Metric / Pass-Stop:** Baseline: RTX 4090 / L40S whole-board J/token at matched batch size. Metric: verified whole-board J/token.
- **Cost & Priority:** Owned card / bench meter (or `~$10` AWS for `Vccint`-only sustained decode) · **High**.

### C2. Physical AWS F2 `B=4` Build & Routing Closure (`~74%+` LUT / `61%` URAM Risk)
- **Original source:** [R1_F2_ROPE_CACHE_AND_B4_SIM.md](R1_F2_ROPE_CACHE_AND_B4_SIM.md) (§5), [CLAUDE_AUDIT_R2_SHOTS_AND_SPACEX.md](CLAUDE_AUDIT_R2_SHOTS_AND_SPACEX.md) (§3.2).
- **Blocker (Local Vivado Absence + VU47P Resource Ceiling + Cloud Spend):** Local host lacks Vivado 2025.2; `B=4` projects `~74%+` VU47P LUTs and `~61%` URAM288 (while `B=2` at `41.06%` LUTs closed with `+0.038 ns` WNS); `R1_ROM_ROPE_CACHE` LUTRAM timing at 100 MHz is unproven until route; AWS spend requires approval.
- **Strongest follow-up evidence:** Committed `$0` Verilator ATG passed bit-exact on all 4 contexts (`192.6 ms` under uncalibrated 37-cycle DDR model).
- **Missing decisive test:** Vivado 2025.2 VU47P routed timing/congestion closure for `B=2` and `B=4 + R1_ROM_ROPE_CACHE`.
- **Smallest useful experiment:** Run Vivado 2025.2 HDK build + strict signoff on `r7i.4xlarge` builder (`~$2–$5` per pass), gating AFI/F2 launch strictly on `WNS ≥ 0`, `0` R1 CDCs, `0` R1 DSPs.
- **Baseline / Metric / Pass-Stop:** Pass: `WNS ≥ 0`, `0` R1 CDCs, `0` R1 DSPs, `LUT ≤ 80%`. Stop `B=4` if routing fails closure even after `SSI_ExtraTimingOpt` pass.
- **Cost & Priority:** `~$2–$6` AWS builder *(needs approval)* · **High**.

### C3. Finite-Magma Counter-Models Separating Wilkie Candidates `law_7`, `law_8`, `law_9` (& Z3 Timeouts on 24 Size-6 Candidates)
- **Original source:** [WILKIE_FINITE_COUNTERMODELS.md](WILKIE_FINITE_COUNTERMODELS.md) (§2), [find_countermodels.py](../../experiments/wilkie_countermodels/find_countermodels.py).
- **Blocker (Proven Mathematical Obstruction + Solver Timeout):** `law_1` forces $h(u) = u \star 1$ to be surjective, hence bijective on **every** finite set ($k < \infty$), which mathematically forces `law_7`, `law_8`, and `law_9` to hold in every finite magma. **Important refinement (caught during adversarial review, hand proof pending Lean check):** if guarded `law_6` ($1 \star h(1 \star h(x)) = x$) is assumed unconditionally (as in `all_smaller_unconditional`), `law_6` already forces $h$ to be **injective even in infinite magmas**, so cancelling $h$ in `law_1` derives `law_7`, `law_8`, and `law_9` in *all* magmas (finite and infinite). Therefore, **only the unguarded axiom subset `law_1..law_5` leaves `law_7..law_9` open**. Separately, `24/29` size-6 candidates hit Z3 `unknown` timeouts at $k \in \{5, 6\}$.
- **Strongest follow-up evidence:** `k=3` finite counter-model proved non-derivability of `law_12` and `law_13` from `law_0..law_6`; algebraic proof in §2 closed all finite magmas for `law_7..law_9`.
- **Missing decisive test:** Decide `law_1..law_5 ⊢ law_7..law_9` via ordered completion or an **infinite** counter-model (e.g., on $\mathbb{N}$ or $\mathbb{Z}$ where $h$ is surjective and non-injective, violating unconditional `law_6` while satisfying `law_1..law_5`); run symmetry-broken SAT / `Mace4` on the `24` size-6 candidates.
- **Smallest useful experiment:** Search explicit parameterized infinite magmas on $\mathbb{Z}$ (with surjective non-injective $h$, e.g. $h(2n)=h(2n+1)=n$) satisfying `law_1..law_5` (and breaking `law_7..law_9`), run ordered completion on `law_1..law_5`, and run symmetry-broken SAT (`k=5, 6`) on the 24 size-6 candidates.
- **Baseline / Metric / Pass-Stop:** Independent verifier confirms `law_1..law_5` hold and target fails (or Lean-checked proof of `law_1..law_5 ⊢ law_7..law_9`). Pass: `≥ 1` verified infinite counter-model (or Lean derivation) for `law_1..law_5 ⇒ law_7..law_9`, or new `k≤6` models among the 24.
- **Cost & Priority:** `$0` local · **Medium**.

### C4. Universal Point-Probe / Khovanskii Certification of Periodic Functions (Infinite-Zeros Barrier)
- **Original source:** [ERRATA.md](../../ERRATA.md) (`E-004`), [ForAll.lean](../../lean/EML/ForAll.lean), [Khovanskii.lean](../../lean/EML/Khovanskii.lean), [ComplexityLowerBounds.lean](../../lean/EML/ComplexityLowerBounds.lean) (`sin_scaled_no_finite_pfaffian_circuit`).
- **Blocker (Mathematical Obstruction):** Periodic trigonometric functions have infinitely many zeros and violate Pfaffian finite-zero bounds (`sin_scaled_no_finite_pfaffian_circuit`); false $\Pi_1$ identities pass `1,000/1,000` random Arb probes ([DISCOVERIES.md](../../DISCOVERIES.md#L151)).
- **Strongest follow-up evidence:** [khovanskii.py](../../eml/khovanskii.py) explicitly quarantines periodic functions under the Infinite-Zeros Barrier while certifying polynomial/Pfaffian systems.
- **Missing decisive test / Priority:** Cannot be bypassed by sampling; requires Lean algebraic proofs or bounded-interval certification (`eml-certify`). **Cost:** N/A · **Low** *(hard mathematical boundary)*.

### C5. Commercial Foundry 45 nm / 28 nm / 7 nm SRAM Leakage & Full-Interconnect SDF Signoff
- **Original source:** [R2_SRAM_PHYSICAL_PNR.md](R2_SRAM_PHYSICAL_PNR.md), [R2_IHP_FOUNDRY_SRAM_TILE.md](R2_IHP_FOUNDRY_SRAM_TILE.md), [R2_ACCUM_AND_ADDER_TREE_STUDY.md](R2_ACCUM_AND_ADDER_TREE_STUDY.md) (§5), [CLAUDE_AUDIT_R2_SHOTS_AND_SPACEX.md](CLAUDE_AUDIT_R2_SHOTS_AND_SPACEX.md) (§3.3).
- **Blocker (PDK NDA + Commercial EDA Toolchain):** Open `fakeram45` has synthetic `314.5 mW` leakage; open `IHP SG13G2` is 130 nm and cannot retire 45 nm leakage; open-source `iverilog` skips some multi-fanout `INTERCONNECT` VPI SDF arcs (requiring commercial VCS/Xcelium + NDA foundry SRAM compilers and multi-corner PVTs).
- **Strongest follow-up evidence:** `R2_SRAM_PHYSICAL_PNR.md` bounded sensitivity (`19.078 mJ/tok` w/ published 45 nm LP standby vs `59.377 mJ/tok` raw FakeRAM), and `R2_ACCUM_AND_ADDER_TREE_STUDY.md` annotated 100% of cell `IOPATH` delays in SDF.
- **Smallest useful experiment:** Obtain academic/MPW PDK + SRAM compiler access (e.g., TSMC 28 nm/65 nm or GF 22FDX via Europractice/MOSIS/partner) and re-run the `64×4` tile flow.
- **Cost & Priority:** Foundry NDA / MPW partnership · **Medium**.

### C6. Tiny Tapeout Physical Silicon Bring-Up & 50 MHz Active Power Measurement
- **Original source:** [TT_IHP27A_SUBMISSION.md](TT_IHP27A_SUBMISSION.md), [CLAUDE_AUDIT_R2_SHOTS_AND_SPACEX.md](CLAUDE_AUDIT_R2_SHOTS_AND_SPACEX.md) (§3.4).
- **Blocker (Shuttle Lead Time + RP2040 PIO/DMA Firmware):** `Tiny Tapeout IHP 27a` closes 8 March 2027, so physical dies do not yet exist. MicroPython pin toggling cannot sustain 50 MHz active duty (`power_loop` needs RP2040 PIO+DMA firmware for repeating `start + 4×issue` cycles + verified 50 MHz PWM clock).
- **Strongest follow-up evidence:** Official TT CI passed 100% green (`50 MHz`, `+5.121 ns` slack, `0.460 mW`, `10/10` precheck, `gl_test` PASS) and `selftest` reproduced `(38001, 38976)` bit-exact in RTL.
- **Smallest useful experiment:** Write and oscilloscope/logic-analyzer-verify the RP2040 PIO+DMA 50 MHz firmware on a `$4` Pico before die delivery; execute full bring-up once silicon returns.
- **Cost & Priority:** `$0` firmware prep (`$4` Pico) / waiting on shuttle · **Medium**.

### C7. Proven Algebraic / Physical Domain Obstructions (Octonion Composition, Literal `p`-adic EML, FitzHugh–Nagumo Positive-Current Translinear Circuit, Compact `RH_EML`, Noncommutative $M_n(\mathbb{C})$ Model)
- **Original source:** [CATEGORY_THEORY_AND_ALGEBRAS.md](../CATEGORY_THEORY_AND_ALGEBRAS.md) (§2.3, §2.4(d), §2.4(f)), [eml-translinear-analog/README.md](../../EML-based%20Products/eml-translinear-analog/README.md#L15-L17), [RHDomainCheck.lean](../../lean/EML/RHDomainCheck.lean), [DISCOVERIES.md](../../DISCOVERIES.md#L126).
- **Blocker (Proven Obstructions):** (1) Octonion $\mathbb{O}$ non-associativity blocks morphism composition; (2) literal $p$-adic `exp_p(1)` diverges ($v_p(1)=0 \le 1/(p-1)$); (3) FitzHugh–Nagumo positive-current translinear circuit hits $b \le 0$ / complex on `100%` of samples (`0/4000`); (4) compact `RH_EML` formally disproved at $n=3, d=2, j=1$ (`¬ RH_EML`, superseded by `EML.Programs.rh_program_iff`); (5) noncommutative $M_n(\mathbb{C})$ breaks `exp(A-B)=exp(A)exp(-B)` (Zassenhaus defect) and transpose equivariance blocks $AB$.
- **Missing decisive test / Priority:** None — formal obstructions. Any follow-up must change the formalism (`eml_p`, `EML.Programs`, bilinear tensors). **Cost:** N/A · **Low**.

### C8. Local Infrastructure / External Artifact Blockers (Host RAPL Energy, Stopped RunPod `exp9` Weights, Offline Arkworks Cache, Local Vivado Absence)
- **Original source:** [PHOTO_AND_FPGA.md](../../experiments/jepa_2_0/PHOTO_AND_FPGA.md), [DECODER_RANKER_ALPHA0_EVAL.md](DECODER_RANKER_ALPHA0_EVAL.md) (§1.2), [eml-fast-bilinear/KILLTEST_PLAN.md](../../EML-based%20Products/eml-fast-bilinear/KILLTEST_PLAN.md#L3).
- **Blocker:** Host kernel denies RAPL energy reads; `25.8M` `exp9` GPU checkpoints sit on stopped RunPod pod `u84lvt44rg70qm`; offline Cargo cache lacks Arkworks crates; local machine lacks Vivado 2025.2.
- **Smallest unblock step:** Populate Cargo cache for `eml-fast-bilinear` Arkworks benchmark (`$0`); pull/retrain `exp9` checkpoints only if GPU spend is approved; run Vivado on EC2 builder when approved. **Priority:** Low–Medium.

---

## 6. Section D — Adequately Tested Negative or Superseded Ideas (Closed)

*Do not relist these as untested or repeat them without stating explicitly what mechanism changed.*

| # | Idea / Claim | Verdict | Exact Evidence & Why Closed |
|---:|---|---|---|
| **D1** | **R3-2 Equal-Byte Complex-Linear LM (`W = A + iB`, `4b/eff real`)** | **KILLED (`STOP_COMPLEX_LM_PATH`)** | [R3_COMPLEX_LM_KILLTEST.md](R3_COMPLEX_LM_KILLTEST.md) (3 seeds, 9 models, bit-exact OpenMP): equal-width `0.5×` lost `+0.11785` nats in BF16 and `+0.11689` vs equal-byte Real INT4-g32; equal-params removed compression (`0.985×`), grew KV `1.33×` & energy `2.19×`; real activations had `0.18–0.19` static / `0.78–0.80` dynamic decades so `INT8×2` tied `R3 Q14` within `0.0002` nats; RTL `flat_to_sheet_reenc` added `+0.0022–+0.0032` nats. *(Distinct wave-basis/recurrent mechanisms are specified separately in [WAVE_DIRECTION.md](WAVE_DIRECTION.md).)* |
| **D2** | **R3 Complex Silicon for Radar/6G, Ultrasound/MRI, Static FNO/Whitening, CGH FFTs, Polar RoPE** | **RETIRED / FROZEN (`$0`)** | [R3_1B_OPTIMIZATION_AND_APPLICATIONS_DEBATE.md](R3_1B_OPTIMIZATION_AND_APPLICATIONS_DEBATE.md), [ERRATA.md](../../ERRATA.md) (`E-008`): fair block-scaled/equalized `INT8×2` beat `R3 CLog8` `1.7×–4.6×` on radar (`11.0%` vs `50.8%` same-bin), FNO (`0.60%` vs `1.78%`), SSM (`0.86%` vs `1.45%`), static 4–5 dec whitening (`0.70%–0.85%` vs `1.96%–2.77%`); routed `FP8×2` tied `R3`; `flat_to_sheet_reenc` (`3.31 pJ`) lost `0.80×` on FFTs; Polar RoPE lost `0.73` vs `0.010` KL and is `< 2%` energy. |
| **D3** | **Log8 Binned Accumulators (2-bin / 8-bin)** | **REJECTED** | [log8_binned_accumulator/README.md](../../experiments/log8_binned_accumulator/README.md), [OPEN_GAPS_2026_12_25.md](OPEN_GAPS_2026_12_25.md) (#12): post-route 45 nm (16 MACs/clk), 8 bins cost `3.27×` area & `+54%` energy (`2.376` vs `1.546 pJ/MAC`); 2 bins cost `+28%` area & `+14%` energy; accuracy gain (`0.49% → 0.05%`) swamped by `3.9%` input rounding. |
| **D4** | **Unpipelined Small Log8 Adder Trees ($K = 2, 4$) with 4-Ctx Weight Sharing** | **REJECTED (all 4 variants)** | [R2_ACCUM_AND_ADDER_TREE_STUDY.md](R2_ACCUM_AND_ADDER_TREE_STUDY.md) (Item 14): extracted-SDF combinational glitch multipliers jumped `3.01× → 3.70× (K=2) → 4.91× (K=4)`, worsening raw tile SDF energy (`+1.90%` / `+17.28%`) and SDF+SRAM (`+9.20%` / `+37.43%` at 16-MAC; `+2.25%` / `+17.32%` at 256-MAC). Pipelining erases FF savings. |
| **D5** | **Log8 Array v2 Octave-Bucket / Cutoff-80 Data Gating** | **REJECTED** *(superseded by R2 ICG + 29b)* | [R1_ARRAY_V2_LOG_NATIVE.md](R1_ARRAY_V2_LOG_NATIVE.md): missed area (`-7.17%` vs INT8, `+1.97%` larger than v1) and energy (`+1.65%` worse than INT8 on DeepSeek tile); cutoff 80 raised NLL on all 3 checkpoints (`+0.278` DeepSeek, `+0.079` SmolLM2, `+0.028` Pythia); missed 5 ns timing (`-8.15 ns`). |
| **D6** | **Standalone EML Gaussian Ray-Casting Renderer & Log8/CLog8 Screen-Space Rasterization / Z-Buffer** | **STOP / KILLED** | [GRAPHICS_KILLTEST.md](GRAPHICS_KILLTEST.md) (380 paired Radeon trajectories + 1080p HD `35–37 s` vs `0.70–0.82 s`, best ratio `0.2194×`, `10.5 dB` PSNR at `N ≥ 256`); [R3_GRAPHICS_WAVE_OPTICS_KILLTEST.md](R3_GRAPHICS_WAVE_OPTICS_KILLTEST.md) Kernel 5 (`664–54,133` seam cracks, `89.4%–99.4%` Z-fighting vs `FP32` `0` cracks / `0%`). |
| **D7** | **Continuous Soft-DAG Complex-EML Symbolic Regression** | **KILLED** | [EXPERIMENT_EML_KILLTEST_REPORT.md](../../EXPERIMENT_EML_KILLTEST_REPORT.md) (Kill-Tests A/A2): `0/12` OOD extrapolation (`2×–3×`) vs `8/12` for discrete `Real-GP` (`21.7 s` vs `99.2 s`). |
| **D8** | **ZK-SNARK Halo2/Plonky3 Single-Table EML** | **KILLED** | [EXPERIMENT_EML_KILLTEST_REPORT.md](../../EXPERIMENT_EML_KILLTEST_REPORT.md) (Kill-Test C): Pure-EML ("FakeMul") `25×–100×` slower (`0.01×–0.04×`); hybrid 1-table tied/lost (`0.84×–1.01×`). |
| **D9** | **Quantum FT `GateNet` 2q Synthesis, NISQ `{CX,U3}` Synthesis, & 3-Qubit Peephole Plugin** | **KILLED / PARKED** | [EXPERIMENT_EML_KILLTEST_REPORT.md](../../EXPERIMENT_EML_KILLTEST_REPORT.md) (Kill-Test B & B2), [QUANTUM_DESK_CHECK_AMY15.md](../../EML-based%20Products/eml-quantum-circuits/QUANTUM_DESK_CHECK_AMY15.md): fair `T+T†` counting tied `20/20` (`18 T` vs `18 T`) with `Qiskit+PyZX` (`8.5×` slower) and `4/4` on textbook Pauli (`QFT_3` fails rounding); Amy-15 desk check left only `7.72%` (`< 10%`) non-`GF(2^k)` headroom. |
| **D10** | **Voltage-Mode Literal-EML Translinear Analog Silicon (& Analog Log-Amp MRI Stage)** | **KILLED** *(no tape-out)* | [eml-translinear-analog/README.md](../../EML-based%20Products/eml-translinear-analog/README.md): lost to 28 nm/7 nm digital on all 4 workloads (`47×–3,890×` worse energy at 4–8b), ENOB capped `≤ 7.0b`, `-1 bit/stage` on `a`-port chains. [eml-syzygy-sensor/README.md](../../EML-based%20Products/eml-syzygy-sensor/README.md): analog log stage rejected for MRI (`0.017 dB` unattainable). |
| **D11** | **`EML-4S` "21.9% Fewer MD Forces Than PEFRL" & `EML-5S` "Half MD Force Cost"** | **WITHDRAWN / FALSIFIED** | [ERRATA.md](../../ERRATA.md) (`E-006`), [EXPERIMENT_EML_KILLTEST_REPORT.md](../../EXPERIMENT_EML_KILLTEST_REPORT.md) (Red-Team #7): coarse `dt`-grid artifact in `exp22`; finer `exp23` tied `PEFRL` (`2,120 / 2,800 / 3,680` forces); 5-stage `EML-5S` at `2.5 fs` uses `2×` more force calls/ps than `1.0 fs` Verlet. |
| **D12** | **`so(3)` Full Matrix Product Bilinear Rank `6`** | **FALSIFIED** | [ERRATA.md](../../ERRATA.md) (`E-003`): true real tensor rank is `9`. Superseded by `so(3)` Lie bracket / cross product (`6 → 5`, Arb `7.02e-72`). |
| **D13** | **BOS-Safe `center8` (`k1`, `mu_cal`) & Float `quant_hooks` Cal-NLL Global `alpha` Selector** | **NULL / FAILED** | [LOG8_7B_GAPS_RESOLUTION.md](LOG8_7B_GAPS_RESOLUTION.md) (§§4.1–4.2): both BOS-safe `center8` variants had 95% CIs spanning `0` on both 7B/8B models (keep standard `k - k[0]`); float `quant_hooks` cal-NLL selector failed both halves of its gate (`Qwen α*=0.0`, `Llama α*=0.5`). |
| **D14** | **`W4-Log4-g64` "3.7× Win / HBM-Offset" & "Dual Mode Is FREE" Claims** | **WITHDRAWN / SUPERSEDED** | [CLAUDE_AUDIT_R2_SHOTS_AND_SPACEX.md](CLAUDE_AUDIT_R2_SHOTS_AND_SPACEX.md) (§§2.2, 3.1), [R2_LOG4_KILLTEST.md](R2_LOG4_KILLTEST.md) Addendum, [R2_4WAY_POST_ROUTE_SILICON.md](R2_4WAY_POST_ROUTE_SILICON.md): 8-seed replication tied `Log4-Opt g64` with `INT4-g32` (`4-4`); `B=4` HBM saving (`0.248 pJ/MAC`) failed to offset raw 4b MAC deficit (`W4-INT4 Booth` wins raw 4b MAC); Dual mode drops `5%–10%` `Fmax` and jumps `+28.5%` approx-glitch in 8b mode. Superseded by `W4-Log4-g32` ([R2_7B_LOG4_HELDOUT.md](R2_7B_LOG4_HELDOUT.md)). |
| **D15** | **Synthetic SpaceX SEU Claims (`+18.2 pt` Telemetry vs INT8, `62.3%` Synthetic Vision, Legacy `z0` Sparse Weights, Unqualified `"0% Crashes"`)** | **FALSIFIED & SUPERSEDED** | [CLAUDE_AUDIT_R2_SHOTS_AND_SPACEX.md](CLAUDE_AUDIT_R2_SHOTS_AND_SPACEX.md) (§4), [R2_SPACEX_SEU_AND_EDGE_BENCH.md](R2_SPACEX_SEU_AND_EDGE_BENCH.md): input standardization erased the INT8 telemetry gap (`68.1% → 98.9%`); `INT8_SM` tied legacy `Log8` dense and beat `z0` `2.47×` at 90% sparsity; `"0% crashes"` requires ECC on FP16 scales. Superseded by real NASA HiRISE + SMAP/MSL & `R2_Log8_z127` / `R2_Log4_z7`. |
| **D16** | **Signed-Log / Atomic EML Software Speedup on Conventional CPUs & GPUs** | **CLOSED NEGATIVE** | [DEEPSEEK_R1.md](DEEPSEEK_R1.md), [R1_SOFTWARE.md](R1_SOFTWARE.md), [R1_TRAINING.md](R1_TRAINING.md), [EQUIVALENCE.md](EQUIVALENCE.md), [EML_CHAT.md](EML_CHAT.md): CPU inference `13.4×` slower (`8.11 s` vs `0.61 s`), CPU SGD `4.71–5.24×` slower (`15×` vs BLAS), expanded EML training `10.6×` slower, Radeon tiled training `115 ms` vs `79.7 ms`. |
| **D17** | **Naive Outer-`ln` `Signed4` & `P(x)=exp(x)` Q8.24 Hardware Mappings** | **FALSIFIED & SUPERSEDED** | [HANDOFF.md](../../HANDOFF.md#L184) (Campaign I): 100% Gibbs gradient collapse `< eps_AdamW` at 100M; [EQUIVALENCE.md](EQUIVALENCE.md) (§4): Q8.24 saturation at `x=y=3`. Superseded by `LogMuP` / `softplus` split / `R2 Log8`. |
| **D18** | **Superseded Search/Operator/Harness Baselines (`Exp 4` brute-force depth-7, `Exp 27` quotient/alt 2-arg ops, `Exp 33` masked size-predictor diffusion, `R1_CLOUD` 50 MHz `0xaf`, broken `Qwen` `7/50` eager BF16, descending `Log4` sort bug, broken TT `power_loop`)** | **SUPERSEDED / RESOLVED** | [FUTURE.md](../../FUTURE.md), [SingleOperatorUniversality.lean](../../lean/EML/SingleOperatorUniversality.lean), [exp33_size_diffusion_summary.json](../../experiments/exp33_size_diffusion_summary.json), [R1_DIRECT32_LOG8_V2_B2.md](R1_DIRECT32_LOG8_V2_B2.md), [LOG8_7B_GAPS_RESOLUTION.md](LOG8_7B_GAPS_RESOLUTION.md), [R2_7B_LOG4_HELDOUT.md](R2_7B_LOG4_HELDOUT.md), [CLAUDE_AUDIT_R2_SHOTS_AND_SPACEX.md](CLAUDE_AUDIT_R2_SHOTS_AND_SPACEX.md). |

---

## 7. Coverage, Inaccessible Evidence & Explicit Uncertainty

### What Was Audited
- **Root & index docs:** `START_HERE.md`, `HANDOFF.md` (all 778 lines, Nov 19 – Dec 25), `README.md`, `FUTURE.md`, `DISCOVERIES.md`, `RESEARCH_AND_DISCOVERY_NOTES.md`, `ERRATA.md` (`E-001`–`E-009`), `EXPERIMENT_EML_KILLTEST_REPORT.md`, `TRUST_BOUNDARY.md`, `docs/FEEDBACK_AUDIT.md`, `docs/TOOL_ROUTES.tsv` (all 70 routes), `docs/audit_2026_12_17/README.md`, `docs/CATEGORY_THEORY_AND_ALGEBRAS.md` (all 1,168 lines), `docs/EML_BENCHMARKS.md`, `docs/FULL_RUN_DISCOVERY_AND_EMERGENCE.md`.
- **Research reports (`docs/research/`):** 40+ primary reports covering R1/R2/R3 silicon, F2 FPGA, 7B/8B Log8 & W4-Log4, SpaceX/NASA SEU, compiler feedback, staircase law engine, Wilkie counter-models, decoder-ranker, and native EML LM/memory studies.
- **Experiments, subprojects, products & VCS:** All subdirectories of `experiments/`, `infinity_algebra/`, `universal_tokenization/`, `map_elites_laws/`, `EML-based Products/`, `eml/`, `lean/EML/`, `hardware/`, plus `git log --all --oneline` (top 200 commits), `git branch -a`, `git tag -l`, and `git worktree list`.

### Inaccessible or Unverified Evidence
1. **Binary / bulk archives not parsed directly:** `docs/executive/INVESTOR_DECK.pptx` (preserved untouched; companion `INVESTOR_DECK.md` checked), `registry.db` (`275 MiB` SQLite binary; metrics cited from `docs/audit_2026_12_17/README.md` and `FUTURE.md`), and `experimental-transcript-nov.txt` (`428 KB` raw log, not read line-by-line).
2. **Gitignored / volatile local directories:** `corpus/*.pt`, `experiments/eml_lm_scaling/local_runs/`, `experiments/eml_lm_scaling/results_campaign2_*`, `experiments/lefttosolve/lts/`, `/tmp/eml-r1`, `/tmp/eml-qwen`, `/tmp/d32l`, and `/dev/shm/*` OpenROAD databases.
3. **External / remote repositories and pods:** Stopped RunPod pod `u84lvt44rg70qm` (`25.8M` `exp9` checkpoints), sibling checkouts (`../eml-chip`, `../GrowwOptionsLab`, `../CryptoLab`), private repo `sachmeetsb/eml-certify-prereg`, external Fungrim clone, and offline Arkworks Cargo cache.
4. **Uncommitted working-tree state preserved untouched:** This audit classifies strictly from committed `HEAD` (`838fe60`) evidence and leaves all unrelated uncommitted working-tree files untouched.
