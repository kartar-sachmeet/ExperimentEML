# ERRATA & Honest Corrections Log

This file transparently records every mathematical bug, numerical looseness, or hypothesis gap caught during development—preserved publicly without stealth-editing prior results.

---

### E-001: QSVT Softmax Polynomial Rational Rounding Exceeded Unitary Bound `1.0` (`2026-12-03`)
- **Affected module:** `eml/quantum_attention.py` (`discover_qsvt_softmax_poly`)
- **What happened:** In the first RTX 4090 sweep (`exp19_gpu_all_bets_summary.json`), clamping continuous optimization at `<= 0.995` followed by `Fraction.limit_denominator(512)` pushed the rational polynomial's 256-bit Arb maximum on `[0, 1]` to `1.000624` (`qsvt_unitary_bounded_le_1 = false`), which violates the QSVT singular-value block-encoding bound $|P(x)| \le 1$.
- **Fix & Current Status:** Clamped optimization penalty strictly to `<= 0.985` before rational snapping. Verified in 256-bit Arb (`exp19_all_bets_summary.json`, `test_bet4_quantum_attention_and_n5_predicate`): `arb_256b_max_val = 0.986228 <= 1.0`, $L_\infty = 0.0138$, 4-token attention cosine similarity `0.999934`.

### E-002: Surface Code Mid-Cycle Hook Fault Propagation & Cycle $t+1$ Detection (`2026-12-03`)
- **Affected module:** `eml/willow_105.py` (`run_105q_willow_qec_verification`)
- **What happened:**
  1. Initial fault check injected a `Z` error on an X-ancilla inside a `CZ`-based circuit; in native `H(dq) CZ(anc, dq) H(dq)` gates, an **`X` fault** on the ancilla conjugates across `CZ` to `Z_dq` and `H_dq` to `X_dq` (the actual hook error).
  2. Data errors injected in rounds `2` and `3` occur *after* neighboring plaquettes have already interacted with that data qubit in Cycle $t$, so they trigger syndrome flips cleanly in **Cycle $t+1$**.
- **Fix & Current Status:** Updated fault injection to check both Cycle $t$ and Cycle $t+1$ syndromes on all `d=3, 5, 7 (105q)` surface code checks; `test_bet3_willow_105q_surface_code_and_gadgets` passes deterministically.

### E-003: `so(3)` Matrix Product Bilinear Rank (`9`) vs `so(3)` Lie Bracket Rank (`5`) (`2026-12-03`)
- **Affected module:** `eml/bilinear_tensor_gpu.py`
- **What happened:** Initially targeted bilinear rank `6` for the full $3\times 3$ matrix product $[a]_\times [b]_\times = b a^T - (a\cdot b)I$. Since $[a_i b_j]$ contains 9 linearly independent outputs, its true tensor rank over $\mathbb{R}$ is `9`, not `6`.
- **Fix & Current Status:** Refocused on the **3D Vector Cross Product / `so(3)` Lie Bracket** $[a]_\times [b]_\times - [b]_\times [a]_\times = a \times b$, where the RTX 4090 + CPU solver discovered a pure integer (`div=1`) rank-5 algorithm (`6 -> 5`, `-16.67%`, Arb `7.02e-72`).

### E-004: Point-Probe Arb Certification vs Universal Quantification (`Ongoing`)
- **Context:** As proved in `lean/EML/ForAll.lean`, floating/point-probe checks cannot prove universal identities containing periodic functions without structural arguments (e.g., Davis–Matiyasevich–Robinson or Khovanskii zero counts).
- **Mitigation:** `eml/khovanskii.py` upgrades polynomial and Pfaffian ODE/special-function claims with explicit Rolle/Khovanskii finite-zero multi-point bounds, while strictly flagging periodic trigonometric functions under the Infinite-Zeros Barrier.

### E-005: Total-Real `O.mul` Constant Overflow & Diagonal Surface-Code DEM Distance (`2026-12-04`)
- **Affected modules:** `eml/bilinear_tensor_gpu.py` (`certify_bilinear_scheme_arb`), `eml/willow_105.py` (`_build_z_dem_shortest_paths`)
- **What happened:**
  1. In total-real `EML` mode (`Ops.mul` expanding through `exp(exp(...))`), scaling terms by integer literals `|k| >= 12` (encountered in `Sym_3` and `Toom-3` certificates) triggered `OverflowError: exp argument out of range`.
  2. Initial 3D surface-code DEM distance estimates used grid Manhattan distance `|dr| + |dc| = 2` between diagonally adjacent rotated-surface-code Z-stabilizer plaquettes, even though single data `X` faults connect diagonally neighboring plaquettes at weight `1`.
- **Fix & Current Status:**
  1. Replaced integer-constant multiplications in `certify_bilinear_scheme_arb` with `_safe_int_mul` double-and-add trees; all `9/9` Bet-2 kernels pass 256-bit Arb (`<= 1.17e-67` / `<= 1.80e-65`).
  2. Built exact BFS shortest paths (`_build_z_dem_shortest_paths`) over the rotated Z-detector hyperedges for MWPM decoding; Monte Carlo immediately recovered clean threshold suppression (`Lambda(3->5) = 4.25x` staggered vs `1.06x` naive at `p = 0.002`).

### E-006: `EML-4S` "21.9% fewer forces than PEFRL" Was a Step-Grid Artifact (`2026-12-09`)
- **Affected claim:** `README.md` results table, Exp 22–24 row: "`EML-4S` saves **21.9% forces / 22.1% wall-clock** vs Omelyan PEFRL at `rel_rms_dE <= 1e-5`".
- **What happened:** The figure compared the cheapest passing runs on exp22's coarse `dt` grid (`exp22_liquid_argon_md_summary.json`): `EML-4S` 2,500 forces vs PEFRL 3,200. PEFRL's grid simply had no point between them. On exp23's finer grid (`exp23_argon_fg_respa_summary.json`), the two schemes need identical force counts at every target: 2,120 / 2,800 / 3,680 at `1e-4 / 1e-5 / 1e-6` (wall-clock 525.7 vs 528.3 ms at `1e-5`).
- **Fix & Current Status:** README row rewritten to report the exp23 numbers: `EML-4S` ties PEFRL; `EML-5S` is 17% / 5% cheaper at `1e-4 / 1e-5` and 9% dearer at `1e-6`. The FG-4A and r-RESPA savings (published methods) are unchanged, now stated with their extra force-gradient and short-range passes. Consistent with the Dec 7 kill-test (`EXPERIMENT_EML_KILLTEST_REPORT.md`), which had already dropped the "cheaper MD" pitch.

### E-007: Covering Lawbook Lift Overcounted by 3 Laws (`2026-12-24`)
- **Affected claim:** `docs/research/COVERING_LAWBOOK_LIFT.md` and the documents citing it: "**671 / 675 (`99.41%`)** non-global laws lift unconditionally", with only 3 or 4 exceptions.
- **What happened:** `eml/covering.py` labelled a law global after 10 fixed probes. `lawi_932`, `lawi_960` and `lawi_1156` passed all 10 but fail elsewhere by integer multiples of `2πi` (for example `lawi_960` at `Sheet(0.379 − 0.163i)`). `law_63`, labelled global on `Sheet` inputs, also fails there. The wording "unconditional global identities" also presented probe evidence as proof.
- **Fix & Current Status:** `lift_lawbook_jsonl` now adds 600 seeded random probes per law and confirms each mismatch at 350 digits. Corrected count: **668 / 675 (`98.96%`)** pass every probe and **7** have confirmed counterexamples. The 668 remain probe-true, not individually Lean-proved. The Lean theorems in `EML.Covering` are unaffected.

### E-008: `R3-0`/`R3-1` Simulated-vs-Routed Mismatch, Un-Booth'd `INT8×2`, Global-Scale Strawman & Missing `FP8×2` Baseline (`2026-12-24`)
- **Affected claims:** `docs/research/R3_GENERALIZED_ARCHITECTURE.md` ("INT8×2 fails functionally" on radar/FNO/SSM, "BF16×2 is the lowest-precision working competitor") and `docs/research/R3_1_PE_PHYSICAL_PNR.md` (`1.487×` area / `1.404×` energy vs `INT8×2`, `> 1.85×` analytic vs `BF16×2`, Mode 2 unary compatibility).
- **What happened:**
  1. `R3-0` accuracy benchmarks ran `R3Tile(acc_frac_bits=14, use_max_shift=True)`, whereas routed `pe_r3_unified.sv` was `FRAC_BITS=10` with no `k_min` subtractor (`Q10` no-shift misses the `-62 dB` radar target completely and hits `100%` error on FNO `|k| ≥ 8`).
  2. `R3-0` gave `INT8×2` one global scale per tensor while `R3` received per-output dynamic max-shifts. Under fair per-bin/per-mode/per-block scaling, `INT8×2` passes all three workloads and beats `CLog8` `1.7×–3.0×` (`0.63%` vs `1.83%` radar, `0.60%` vs `1.78%` FNO, `0.86%` vs `1.45%` SSM). Even inside the same range bin (`0 dB` clutter + `-40 dB` target), `INT8×2` beats `R3` (`11.0%` vs `50.5%`–`50.8%`).
  3. `pe_int8_complex.sv` was synthesized without Yosys `-booth` (adding `-booth` shrank it 18% to `2,543 µm²` / `4.58 pJ`), and the 16-bit `FP8-E4M3×2` baseline (`2,016 µm²` / `3.57 pJ`, virtual tie with `pe_r3_unified`) was omitted.
  4. `pe_r3_unified.sv` Mode 2 unary ops used signed `u` incompatible with Mode 1 unsigned `u` (`inv(0) = 0`), Mode 2B HMM was absent from RTL, and `gen_vectors.py` stepped angles by 3 (`86/256`).
- **Fix & Current Status:** Resolved in Milestone **`R3-1b`** ([R3_1B_OPTIMIZATION_AND_APPLICATIONS_DEBATE.md](docs/research/R3_1B_OPTIMIZATION_AND_APPLICATIONS_DEBATE.md), `hardware/r3_complex_pe/r3_1b_rows.sv`): routed fair 4-way `8×1` broadcast rows (`R3 Q10/20b`, `Q10/24b`, `Q14/32b`, `INT8×2 Booth`, `FP8-E4M3×2 Q10 & Q14`, `BF16×2 Q14`) plus a zero-multiplier `flat_to_sheet_reenc` (`1,670 µm²`, `3.31 pJ/conv`) with `0` DRC and `0` unannotated VCD pins, fixed Mode 2 to unsigned `u` with `div_zero_flag`, ran exhaustive `256 × 256` angle checks, and cross-model audited all 7 applications (freezing complex `R3` at `$0` research and retiring radar/ultrasound/MRI/CGH/static-FNO claims).

### E-009: Overstated Qwen2.5-7B GSM8K "Preservation" Claim & Missing `BF16+LoRA` Control Caveat (`2026-12-25`)
- **Affected claims:** `docs/research/LOG8_7B_BASELINES_AND_FRESH_EVAL.md` lines 88 & 94 ("preserving base Qwen2.5-7B's full math reasoning accuracy" / "proof that Log8 preserves Qwen2.5-7B's ~85% math generation capability"), copied into `docs/paper/ZERO_MULTIPLIER_LOG8_TRANSFORMERS.md` and `docs/paper/main.tex`; plus `Log8-LoRA` vs un-tuned `BF16` summaries across `README.md`, `START_HERE.md`, `HANDOFF.md`, `docs/research/LOG8_7B_HELDOUT_RESULTS.md`, and `docs/executive/*.md`.
- **What happened:**
  1. On `Qwen2.5-7B` 4-shot GSM8K generation, the `BF16` reference on the same harness was broken (`7/50`), so no valid `BF16` reference score was measured; claiming Log8 "preserves" ~85% accuracy compared against an unmeasured external number rather than a working reference.
  2. Every `Log8-LoRA` / `qat-center8` NLL result (`+0.003061` / `+0.003265` on Qwen, `+0.014970` / `+0.004738` on Llama) was evaluated against **un-tuned `BF16`** rather than a matched `BF16+LoRA` control trained with the same calibration split, steps, learning rate, and seeds; part of the observed gain may come from the extra calibration-split training.
- **Fix & Current Status:** Reworded Qwen GSM8K claims across all Markdown/LaTeX docs to state only that Log8 Qwen solved `42–44` of `50` and that preservation relative to base `Qwen2.5-7B` is **untested** until a working BF16 reference runs on the same harness; added the explicit `BF16+LoRA` control caveat next to every `Log8-LoRA` result. (`docs/executive/INVESTOR_DECK.pptx` left untouched for manual update in LibreOffice.)
- **Follow-Up Resolution (`2026-12-25`, [LOG8_7B_GAPS_RESOLUTION.md](docs/research/LOG8_7B_GAPS_RESOLUTION.md)):** Both gaps were subsequently resolved on H100 (`HELDOUT_REAL`, Codex-audited): (1) 1-factor toggles on `gsm8k_diag_25` isolated the `7/50` (`5/25`) collapse to uncentered `bfloat16` eager attention (`eager_fp32_attn`, `sdpa_bf16`, and `eager_bf16_centered` each independently restored `24/25 = 96%`), and on `300` disjoint paired GSM8K problems under FP32 attention (`working_quant_hooks`, 4-shot), untrained `Log8-center8` (`251/300 = 83.67%`) preserved working `BF16` (`250/300 = 83.33%`, `+0.33 pp [-2.67, +3.33]`, McNemar `p = 1.0000`); (2) on brand-new unseen `fresh_v2` (`96` docs, 2 seeds, exact integer `eval_7b.Runner`), matched `Log8-LoRA (CE) − BF16+LoRA (CE)` on `Qwen2.5-7B` landed at `+0.009597 [+0.00346, +0.01569]` (95% CI `< +0.02`), while `Log8-LoRA (KL)` showed small calibration drift (`-0.00317` Qwen, `-0.00731` Llama; pure quant `+0.02187` Qwen, `+0.01739` Llama; Llama `BF16+LoRA (CE)` overfit `+0.1243`). The older `LOG8_7B_BASELINES_AND_FRESH_EVAL.md` caveats stay preserved for the historical `N=50` / un-controlled runs.
