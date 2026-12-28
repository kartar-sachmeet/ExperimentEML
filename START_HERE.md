# Start here · ExperimentEML

**Working on a commercial problem?** Follow the [commercial workflow](EML-based%20Products/START_HERE.md) from customer brief to benchmark and pilot decision. See the [portfolio review](EML-based%20Products/COMMERCIAL_PORTFOLIO.md) for evidence and priorities.

**New agent prompt** — “Read START_HERE.md and follow it. My task is …”

**Resuming hardware, formal verification, or 7B/8B work?** Check the latest 28 December verified evidence below before older December handoffs ([20 December hardware handoff](docs/research/R1_HARDWARE_HANDOFF.md)).

| Goal | Start with | Current status (28 December 2026) |
|---|---|---|
| **CertiMath-HW** (Flatten-Then-Certify KT-2: Lean-proved flat netlists + OpenROAD detailed route + `Softmax8`) | [KT-2 Report](docs/research/CERTIMATH_FLATTEN_KT2.md) · [Codex R2 Audit](docs/research/AUDIT_R2_TRACK1_CODEX.md) · [KT-1](docs/research/VERIFIED_MATH_HW.md) · [test_certimath_flatten.py](tests/test_certimath_flatten.py) | **`PASS` with scope limits (`16/16` tests, Codex R2 audited, reboot-proofed off `/dev/shm`):** `2,449` Lean theorems across `147` modules (`0` `sorry`, strictly `[propext, Classical.choice, Quot.sound]`), `9/9` planted faults rejected, `8/8` fresh Yosys & `12/12` post-route AIG re-imports byte-identical. Proved `Exp16Flat` (`0.9213×` area / `0.9311×` delay detailed-routed), `Rsqrt16Flat` (`0.9260×` / `0.8880×`), `Exp24Flat` (`2^24` inputs, `0.8665×` / `0.9413×`), all 3 unpruned baselines (gains come from pruned arithmetic, not verification), and composed `Softmax8` over `2^128` inputs (`≤ 33/2^18 ≈ 1.26e-4`; arithmetic composition, not full-chip netlist). All 6 arms detailed-routed to `0` checked DRCs (caveat: OpenROAD `DRT-0349` skipped enclosure rules, single typ corner, no power grid, vectorless power). |
| **`eml-certify` v3 Across 3 Production AI Repos** (`vLLM`, `pytorch/ao`, `llama.cpp` — 2 zero-shim native + 1 CUDA-on-CPU) | [vLLM Audit](docs/research/EML_CERTIFY_VLLM_AUDIT.md) · [vLLM R2](docs/research/AUDIT_R2_TRACK2_GEMINI.md) · [torchao Audit](docs/research/EML_CERTIFY_TORCHAO_AUDIT.md) · [torchao R2](docs/research/AUDIT_R2_TORCHAO_CLAUDE.md) · [llama.cpp Audit](docs/research/EML_CERTIFY_LLAMACPP_AUDIT.md) · [llama.cpp R2](docs/research/AUDIT_R2_LLAMACPP_GEMINI.md) | **3-for-3 Round-2 cross-audited (`83/83` tests PASS: `35` vLLM + `24` torchao + `24` llama.cpp):** Found **23 confirmed real defects** (**10 independently rediscovered upstream tracked bugs/PRs**, **5 brand-new PR-worthy bugs filed upstream**, **8 real low-sev**, **2 false positives killed by R2**). **Filed new issues:** `vllm-project/vllm#78482` (F7 RoPE sticky downcast) & `#78483` (F4 dynamic FP8 floor); `pytorch/ao#5280` (F11 `AffineQuantizedMSEObserver` losing `20/20` seeds to MinMax on ReLU/GELU/Sigmoid by `2.59×–3.47×`) & `#5281` (F7 `fp16` weight-scale overflow); `ggml-org/llama.cpp#36124` (F1 `Q6_K`/`Q5_K`/`Q4_K` `fp16` block-scale `d` underflow hitting `32` recoverable `Qwen3.5-9B` super-blocks). **`arb_unique_findings = 0/23`** (`float64` + adversarial boundary probes catch all 23; Arb uniquely resolves 1-ULP ties & proves continuum bounds such as ggml AVX2 `exp` `≤ 1.13 ulp`). |
| **Pure-Math EML Frontier** (Wilkie `law_7..9`, Rust e-graph `n=7`, `EML.Tropical`) | [Math Frontier](docs/research/EML_MATH_FRONTIER.md) · [Gemini R2 Audit](docs/research/AUDIT_R2_TRACK4_GEMINI.md) · [Tropical.lean](lean/EML/Tropical.lean) · [test_eml_math_frontier.py](tests/test_eml_math_frontier.py) | **`PASS_WITH_SURGICAL_CORRECTIONS` (`15/15` pytest, Gemini R2 audited):** Explicit infinite magma on $\mathbb{N}$ in Lean (`WilkieMagma.lean`, `25` thms, `0 sorry`) proves **`law_7`, `law_8`, `law_9` are NOT derivable from `law_1..law_5`** (unguarded `law_0`/`law_6` implies all 3). Std-only Rust e-graph (`0/252` parity mismatches vs Python `ruler.py`, `60.5×–87.8×` faster) raises `n=7` saturation `4.9% → 99.6–100%`; `n=7` basis is an upper bound (`1,288` unwinding / `1,351` guarded at slack 2, still falling at slack 3; `373` Wilkie candidates confirmed non-timeout). **`EML.Tropical`** (`30` thms, `2,592`-gate `lseVarTree`, ReLU layer limits) now imported in `lean/EML.lean` (`180` modules, `0` axiom violations). |
| **Rad-Hard `R2_Log8_z127` RTL, `W4-Log4`, 4-Bit & Non-Booth `INT8` SDF & Tiny Tapeout PIO Kit** | [R2 Rad-Hard RTL & TT PIO](docs/research/R2_RADHARD_RTL_AND_TT_PIO.md) · [Claude R2 Audit](docs/research/AUDIT_R2_TRACK3_CLAUDE.md) · [Claude R2/NASA audit](docs/research/CLAUDE_AUDIT_R2_SHOTS_AND_SPACEX.md) · [4-bit SDF](docs/research/R2_4BIT_SDF_SHOOTOUT.md) · [29b & non-Booth INT8 SDF](docs/research/R2_ACCUM_AND_ADDER_TREE_STUDY.md) | **IHP 130 nm Rad-Hard RTL (`11/11` tests, Claude R2 audited, downgraded to `PARTIAL_AREA_AND_SPARSE_WEIGHT_SEU_ONLY`):** `R2_Log8_z127` (`0 $mul`) beats `INT8_SM` on area (`~12–14%`) and 90%-sparse weight SEU (`1.32×`, 40k trials), **loses `+11.6%` power at 90% sparsity** under real operand activity, and has **no edge over saturating `FP8`** (`acc` ECC costs `+3.9%` area). Fixed 3 RTL bugs + 4 Tiny Tapeout RP2350B PIO/DMA blockers (verified in sim, not yet on physical board). **45 nm `R2 Log8-29b`:** `3.4916 pJ/MAC` beats non-Booth `INT8-29b` (`5.4212 pJ`, `-35.59%`), while exact 31b `FP8-E4M3` (`2.9633 pJ`) uses `-15.1%` less. **4-bit:** `STOP_4BIT_SILICON_WEDGE`. |
| **Wave Direction & `eml-fast-bilinear` Gate 1–2** | [Wave & Bilinear Kill-Test](docs/research/WAVE_AND_BILINEAR_KILLTEST.md) · [Gemini R2 Audit](docs/research/AUDIT_R2_TRACK5_GEMINI.md) · [test_wave_and_bilinear_killtest.py](tests/test_wave_and_bilinear_killtest.py) | **`SCOPE_NARROWED` (`12/12` tests, Gemini R2 audited):** **`STOP_WAVE_DIRECTION2`** (spectral weights lost `+0.45643` nats vs equal-byte INT4). Direction 3 narrowed to **`CONDITIONAL_SOFTWARE_ONLY`** (`SignedReal ±r` closes `50–90%` of complex NLL gap on seed 101; complex `Hybrid` lost `-8.98 pp` direct scope vs `RealHybrid`; `0–5/1,536` multi-hop). **`eml-fast-bilinear` → `PARK_REFERENCE_LIBRARY`** (`0` novel ranks across 13 kernels; BN254 Groth16 speedup `1.038×` vs `1.10×` bar, same `2^13 = 8,192` QAP FFT domain; C99 `2–5×` slower than `_ref`). |
| Tiny Tapeout 130 nm CMOS chip | [IHP 27a submission](docs/research/TT_IHP27A_SUBMISSION.md) · [SKY130](docs/research/TT_SKY130_SUBMISSION.md) · [PIO Bring-Up](hardware/tt_r1_log8_reuse/host/pio_bringup/tt_ihp27a_pio_dma.py) | **Submitted on `Tiny Tapeout IHP 27a`** (`tt_um_kartar_r1_log8`, `50 MHz`, `+5.121 ns` slack, `0.460 mW`, `10/10` precheck, `gl_test` PASS; RP2040/RP2350B PIO+DMA kit verified bit-exact `(38001, 38976)` in `iverilog` sim — confirm RP2350B carrier board before physical bring-up). `SKY130` (`25 MHz`) also `19/19` precheck PASS. |
| 7B/8B held-out accuracy, Llama W-vs-A diagnosis, Option A `lm_head` smoothing & centered `FP8-E4M3` control | [Llama W-vs-A](docs/research/LLAMA_WA_DIAGNOSIS.md) · [Option A report](docs/research/OPTION_A_LM_HEAD_SMOOTH.md) · [Direction A Phase 1](docs/research/EXACT_BLOCK_GAP_ABLATION.md) · [Centered FP8 control](docs/research/CENTERED_FP8_CONTROL.md) · [gaps resolution](docs/research/LOG8_7B_GAPS_RESOLUTION.md) | **Closed `Log8` 7B/8B accuracy track (`ACTIVATIONS_DOMINATE` / `STOP_OPTION_A_REPORT_CURRENT`):** `Llama-3.1-8B` & `Qwen2.5-7B` decoder error is activation-dominated (`W−A < 0` across all 3 triples); direct `Log8 − FP8` is unresolved on Llama (`3/4` `fresh_v2` contrasts `UNRESOLVED`); key centering (`k - k[0]`) removed `99.62%` of `FP8-E4M3`'s excess Qwen NLL; `fresh_v3` untouched (`0` active pods). |
| R2 `64×4` & `IHP SG13G2` SRAM Tiles; Universal covering & R3 `CLog8` | [IHP SRAM](docs/research/R2_IHP_FOUNDRY_SRAM_TILE.md) · [45 nm proxy SRAM](docs/research/R2_SRAM_PHYSICAL_PNR.md) · [Covering.lean](lean/EML/Covering.lean) · [R3-2 Kill-Test](docs/research/R3_COMPLEX_LM_KILLTEST.md) | **IHP 130 nm SRAM:** routing prototype (`0 $mul`, `10.77 pJ/MAC`, unpowered macros/`6` Metal4 DRCs — does not retire 45 nm leakage). **Complex `R3`:** `STOP_COMPLEX_LM_PATH` at `$0` (equal-width lost `+0.118` nats vs real BF16/INT4; `INT8×2` tied `R3 Q14` within `0.0002` nats). **Frozen.** |
| AWS F2 FPGA inference (`b2_rope` physical board, `b4_rope` routed VU47P) | [Physical `b2_rope` & `b4_rope` report](docs/research/R1_F2_ROPE_CACHE_PHYSICAL_BOARD.md) · [B=2 report](docs/research/R1_DIRECT32_LOG8_V2_B2.md) · [FPGA LUT check](docs/research/R2_FPGA_LUT_PE_CHECK.md) | **Physical `f2.6xlarge` win (`b2_rope`, `agfi-0d50b21ce49eafbc0`, `WNS=+0.006 ns`, `0` R1 DSPs):** `3/3` fresh reloads `R1 PASS` (`2.05×` faster `335.68 → 163.96 ms`, `24.40 dec/s`, `+761` LUTs, `9–11 W` post-run Vccint). `b4_rope` routed `0` errors (`WNS=-1.599 ns`, held). Direction B FPGA LUT PE check: no LUT moat over FP8 (`2,211` vs `2,222` LUTs under `-abc9`). `0` active EC2 / `0` temp S3. |
| `Spin(3)` IMU KT-4, Prior-Art Gate & Memory-vs-GRU Kill-Test | [Prior-Art Gate](docs/research/SPIN3_STATE_TRACKING_PRIOR_ART.md) · [Spin3 IMU KT-4](docs/research/SPIN3_IMU_KT4.md) · [Memory-vs-GRU](docs/research/MEMORY_VS_GRU_KILLTEST.md) · [Geometric Spinors](docs/research/GEOMETRIC_SPINOR_NETWORKS.md) | **`STOP_PATH2_PRIOR_ART_SCOOPED`** (quaternionic `SU(2)`/`SO(4)` parallel-scan SSMs on `A_5`/LM already occupied by Icosian ICLR 2027 `#46254` 500M–3B & Lie-SSMs `arXiv:2610.00329`). **`STOP_CLASSICAL_INEKF_WINS`** on `21` real BROAD IMU flights (`Madgwick`/`InEKF` beat `Spin3` `5/5` regimes). **`STOP_HARD_BYPASS_ADVANCEMENT`** on text scope inversion (`0/6` slices). `EML.SpinorCover` (`14` Lean thms, `0 sorry`) stays in `lean/EML.lean`. |

The repo asks three questions. What can we express and prove with one operation? How can we guess a formula without drawing every possible tree? Which parts of that machinery can help models and hardware?

## Before starting a task

1. Read [AGENTS.md](AGENTS.md) and any instructions for the directory you will change. Read the opening of [README](README.md), the **current** section and newer updates at the top of [HANDOFF](HANDOFF.md), and the [search guide](docs/TOOL_INVENTORY.md). Older handoffs and experiment-specific agent notes are historical context. Follow the dates and check the actual checkout.
2. Establish where you are and what someone else is editing. From the repository root run the following read-only commands. The index needs Git and Python 3.11+ and works without a model, GPU or project dependencies.

```bash
git status --short --branch
git log -1 --oneline
git worktree list
python3 scripts/tool_index.py --coverage
```

3. Search the task terms. Trace **one real path** from a caller through the implementation to a test and saved evidence. Read those files. The example below follows the compiler. Substitute the relevant terms, file and symbol for your task.

```bash
python3 scripts/tool_index.py wavefront FPGA
python3 scripts/tool_index.py --trace eml/compiler_pipeline.py
python3 scripts/tool_index.py --refs compile_and_mine_suite
python3 scripts/tool_index.py --calls
python3 scripts/tool_index.py --feedback compiler
```

4. Before adding a tool, establish what can be reused and what is missing. Check [reviewed routes](docs/TOOL_ROUTES.tsv), [feedback audit](docs/FEEDBACK_AUDIT.md), [corrections](ERRATA.md) and [evidence standards](TRUST_BOUNDARY.md). For compiler or hardware work, follow dispatch through Python, Rust, GPU and RTL as applicable. For feedback work, identify the later decision that actually changes.
5. If search comes up empty, try an alias, search source and reports with `git grep -n -i -e wavefront`, and inspect relevant worktrees separately. The [portable index](docs/TOOL_INDEX.tsv) can include local experiments absent from a fresh clone. Live coverage counts files and documented routes. It cannot tell you what ran. Preserve unrelated changes.

If the user only asks you to onboard, summarize the relevant branches, current evidence and open questions. Wait for a concrete task before editing or launching experiments.

## How the pieces fit

![Three branches from EML to proofs, formula search and models](docs/audit_2026_12_17/branches.svg)

One EML gate computes exp(a) − Log(b). A tree draws every step. A directed acyclic graph (DAG) lets two steps share the same answer. Independent gates at the same depth can run together if the backend supports it. [Architecture audit and model family tree](docs/audit_2026_12_17/README.md) · [Parallelism by backend](docs/audit_2026_12_17/parallel.md)

| Question | Start in the code | Index routes |
|---|---|---|
| How are expressions identified and proved? | [Trees](eml/tree.py), [Gödel IDs](eml/godel.py), [Lean checker](eml/lean_verify.py), [Lean imports](lean/EML.lean) | `foundation`, `proof`, `strategy`, `rulebooks` |
| How can a target be recovered from samples? | [Rank existing trees](eml/rankers.py), [join partial formulas](eml/ir_mitm_decoder.py), [generate candidates](eml/dag_formula_hunter.py) | `ranking`, `mitm`, `generation`, `decoder`, `proposer` |
| Where do models use EML? | [Byte language models](experiments/eml_lm_scaling/models.py), [adaptive memory](experiments/eml_lm_scaling/adaptive_lm.py), [vision](experiments/jepa_2_0/train_ray_alignment.py) | `byte-lm`, `memory`, `vision`, `continuous`, `imported` |
| What executes simultaneously? | [Compiler](eml/compiler_pipeline.py), [native engine](eml-core-rs/src/gpu.rs), [R1 controller](hardware/r1_control/control.sv) | `compiler`, `native`, `treen`, `neon`, `champion`, `r1` |
| Where do applications live? | [Product directory](EML-based%20Products/README.md), [prior comparisons](EXPERIMENT_EML_KILLTEST_REPORT.md) | `quantum`, `bilinear`, `product-certify` |

Use `python3 scripts/tool_index.py --feedback mining-feedback` with a route name from the table or the studies below to see what is produced, who consumes it and what remains open.

## What feeds back today

```mermaid
flowchart TD
    L[Selected Lean proofs] --> R[Check substitutions and domains]
    P[Source programs] --> D[Shared DAG]
    D --> C[Compare original and rewritten graphs]
    R --> C
    C -->|Optional profile| T[CPU or Vulkan timing and key checks]
    T --> S[Select graph]
    C -->|Structural cost only| S
    S --> M[Mine shared pieces]
    M -->|Optional frozen inputs| F[Search for formulas]
    F --> V[Check samples and lower candidate]
    V -. Future proof review .-> L
```

**Research snapshot · 18 December 2026.** These are reproducible studies. Check the latest handoff and live routes before assuming a job is running or a feature is enabled.

- [Verified rewrites](docs/research/VERIFIED_REWRITES.md) · `verified-rewrites` reduced a joint workload from 241 to 214 gates. Depth stayed at 40. Check the exact statement, hypotheses, definedness and axioms before expanding the four-rule allowlist.
- [Device selection](docs/research/HARDWARE_FEEDBACK.md) · `hardware-feedback` rejected a faster Radeon plan when two discovery keys changed. Compare like-for-like batches and verify `backend_used`. [R1 local qualification](docs/research/R1_LOCAL.md) and [board measurements](docs/research/R1_CLOUD.md) cover a specialized workload. Keep simulated cycles, routed timing and physical runs separate.
- [Mining into search](docs/research/MINING_FEEDBACK.md) · `mining-feedback` improved small-budget recovery from 14 to 18 of 32 with synthetic arithmetic. Existing compiler examples added no solves. An open experiment is whether pieces retained across rounds help independent families. Freeze source ancestry and evaluation splits before selection.
- [Infinity algebra](infinity_algebra/README.md) and [universal tokenization](universal_tokenization/HANDOFF.md) have their own records. Check their integration points before assuming the main pipeline consumes them.

## History and mistakes worth remembering

| Period | What changed | Where to look |
|---|---|---|
| Experiments 1–8 | Trees and indexing led to enumeration, inverse search, lower bounds and laws. | [Experiment summaries](README.md#the-experiments-at-a-glance) |
| Experiment 9 onward | Learned ranking, generation and discovery expanded the search. | [Later studies](README.md#what-the-later-studies-added) and [research notes](RESEARCH_AND_DISCOVERY_NOTES.md) |
| December 2026 | Product comparisons, native wavefronts, model scaling and silicon experiments led to the feedback studies above. | [Dated handoffs](HANDOFF.md) and [audit](docs/audit_2026_12_17/README.md) |

Before repeating a failed approach, state what has changed. [Errata E-001 and E-003](ERRATA.md) explain how rounding broke a bound and why a Lie bracket rank cannot stand in for full matrix multiplication. The [corrected comparison](EXPERIMENT_EML_KILLTEST_REPORT.md) found ties after fair quantum gate counting. A sampled match can suggest a formula. A universal theorem needs its own proof, and finding a short formula does not establish minimality.

## Before handing back work

- Run the relevant route's tests and check outputs. Use [project setup](README.md#run-the-project) for dependencies. Report skips, missing artifacts and unmeasured claims. Never infer a device run from a symbol or an enabled flag.
- After source changes, update affected [routes](docs/TOOL_ROUTES.tsv), run `python3 scripts/tool_index.py --write` and inspect the diff for local-only entries. Keep the handoff current when a research decision changes.
- Verify the index and onboarding links with the offline checks below. Summarize what changed, the evidence and the remaining uncertainty.

```bash
python3 scripts/tool_index.py --check
python3 -m unittest discover -s tests -p test_tool_index.py
git diff --check
```
