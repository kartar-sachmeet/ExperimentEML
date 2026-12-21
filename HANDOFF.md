# Handoff: ExperimentEML — Zero-Multiplier Silicon, 100M EML-LM Scaling, Quantum/Math Discovery & 12 Products

**New to the repo?** [Start here](START_HERE.md) for the architecture, current experiments and required checks.

## Current handoff · 20 December 2026

**[R1 hardware restart guide](docs/research/R1_HARDWARE_HANDOFF.md)** · Includes final SSB archive locations, evidence, local checks and next steps.

- **Custom silicon** — Both [1×1 layouts](docs/research/R1_CHIP.md) passed local LVS and expanded flat and hierarchical checks. The paired Log8 + INT8 candidate goes next to official shuttle precheck and multi-corner timing. No submission.
- **Energy** — The [matched array study](docs/research/R1_ARRAY_ACTIVITY.md) now includes BF16. Log8, INT8 and BF16-input Q14 estimates were 89.37, 96.58 and 152.53 pJ per dot. The smaller paired chip estimated 2.18% higher energy for Log8 than INT8. Keep the [early reload trial](docs/research/R1_RELOAD.md) separate.
- **FPGA** — Hold Direct32 board release. The [uniform FIFO stress test](docs/research/r1_direct32/routed_fifo.md) found 340 negative paths on a diagnostic copy. Preserve the original route and resolve payload constraints, reset, RAM and clock coverage.

[Mining to formula search](docs/research/MINING_FEEDBACK.md) · Reuse shared expressions in the decoder and trace their source families.

[Hardware feedback](docs/research/HARDWARE_FEEDBACK.md) · Pass a representative probe batch to compare both DAGs on CPU or Vulkan before mining.

[Lean-checked compiler rewrites](docs/research/VERIFIED_REWRITES.md) · Enable `verified_rewrites=True` to optimize shared outputs before scheduling and mining.

Before adding a runner, converter or trainer, check the [reuse guide](docs/TOOL_INVENTORY.md) and [source index](docs/TOOL_INDEX.tsv), then inspect the matching tests and results.

[Feedback-loop audit](docs/FEEDBACK_AUDIT.md) · Trace outputs and their consumers with `python3 scripts/tool_index.py --feedback`.

Search the live checkout with `python3 scripts/tool_index.py wavefront`. See [reviewed implementations, checks and evidence](docs/TOOL_ROUTES.tsv) and [search instructions](docs/TOOL_INVENTORY.md).

## Earlier handoff · 19 December 2026

**Direct32 timing.** [Recovered build and trial RTL](docs/research/R1_DIRECT32.md#timing-recovery--19-december-2026). The December 18 drain build routed but missed 100 MHz core setup by 1.864 ns and main 250 MHz setup by 0.543 ns. The new vector pipeline and encoder passed full system and ATG replays at 30,710,089 and 32,280,561 clocks. The [December 19 route](docs/research/R1_DIRECT32.md#routed-timing-met--19-december-2026) met constrained timing with +0.048 ns setup and +0.001 ns hold. All 175 [bus-skew checks](docs/research/R1_DIRECT32.md#bus-skew-on-the-reopened-checkpoint) passed, including 128 native FIFO pointer constraints. Review [overridden FIFO data constraints, reset hazards and RAM enables](docs/research/R1_DIRECT32.md#remaining-signoff-work--20-december-2026) before packaging. The [routed review](docs/research/R1_DIRECT32.md#routed-object-review--20-december-2026) found 362 ignored data delays over budget. Board release remains on hold. The isolated [reset candidate](docs/research/r1_direct32/reset_candidate.md) passed local tests. Check the supervised restart contract and vendor FIFO behavior before integration.

## Earlier handoff · 18 December 2026

**Direct32 vector · HOLD packaging and board use.** The [local audit](docs/research/R1_DIRECT32.md#local-board-audit--18-december-2026) found an empty `r1-direct32-build.KhS7Kh/results`. Monitoring ended after physical optimization samples at 13:52:35 UTC and five polling errors (255). HC confirmed tag `2026_12_18-103830` from ImplCL and verified the post-placement SHA-256. The local campaign record confirms build instance termination at the 210-minute cap. The routed checkpoint, synthesis flags and vendor results remain unverified. The operator marked `board/done` without packaging, AWS access or physical measurements. Review the unmatched multicycle source and high congestion warning with full route, DRC, timing, pulse, CDC/reset, HBM locality, resource, zero R1 DSP and 100/250 MHz evidence. The vector replay matched tokens 692 and 151649, all 56 layers and both logits in 30,696,833 system clocks. ATG took 32,267,087 clocks and rejected both injected faults. Both runs matched all 32 counters and 169,027,168 beats each. Keep the four-reader results below separate.

**HC board operator · HOLD · `2026_12_18-090424`.** The four-reader HBM32 checkpoint matched its recorded SHA-256. Independent [report checks](docs/research/R1_HBM32.md#vivado-qualification) confirmed unresolved CDC, timing coverage and RAM warnings. Stopped before packaging or AWS access. No physical measurements.

### Parallel projection and vector execution

The [direct32 branch of the RTL](docs/research/R1_DIRECT32.md) connects 32 independent readers to 16 banks and 512 lanes. The routed HBM32 implementation still uses four readers. Keep the signatures and layouts separate. Direct32 passed the paired projection tests, with a 6.05× cycle ratio on 1,024 Q rows and 7.42× on 512 down rows. Check the [port layout](docs/research/R1_PACK32.md), [profile](docs/research/R1_PROFILE.md) and full replay acceptance gates before inferring end-to-end performance. R1_VECTOR adds optional activation streaming and an eight-element SwiGLU pipeline. The [custom silicon array](docs/research/R1_ARRAY.md) broadcasts inputs to 256 rows. The direct Log8 rebuild reached extracted timing at 5 ns with 49 capacitance violations. The second repair cleared capacitance but missed hold by 0.496 ps. The third repair passed the routed single-corner checks with +1.3613 ns setup and +9.4 ps hold at 5 ns. INT8 passed the repaired extraction with +24.8 ps hold. BF16 still needs repaired extraction. The [optional early reload](docs/research/R1_RELOAD.md) saved 17 direct and 18 pipelined clocks per switch in simulation. It remains separate from the routed baselines.

The [319-token pilot](docs/research/R1_LOG_QUALITY.md) now has an [8,192-token follow-up](docs/research/R1_LOG_EXPANDED.md). With quantized inputs, Log8 reduced loss by 0.0395 nats/token versus pilot INT8 and 0.0358 versus symmetric INT8 across 64 documents. INT8 led overall with weights alone. These decoded FP32 results support testing Log8 with matched hardware arithmetic. [Certify pilot](EML-based%20Products/eml-certify/PILOT.md) retains both baseline kernels after accuracy and CPU timing checks.

### Direct 32-port F2 and standalone silicon tile

The next candidate is [hbm32](docs/research/R1_HBM32.md). Use all 32 AXI3 ports directly, with the corrected 100 MHz R1 and H0 250 MHz HBM targets. Keep ref_h0 as a control. The new weight layout needs the matching R1_HBM32=1 host, full readback before launch and all 32 port counters. The full native replay matched tokens 692 and 151649 in 104,835,546 clocks with 169,027,168 delivered weight beats across all 32 interfaces. The proposed memory model omits physical waits. The previous AFI is diagnostic only. Local checks do not clear the previous board fault. The December 18 Vivado builder passed native XPM and the integrated HDK control retry, then completed H0 synthesis and route under `2026_12_18-090424`. **HOLD packaging.** All 430,988 routable nets routed at 100/250 MHz constraints with zero R1 DSPs. Global setup/hold slack was +0.091/+0.007 ns and worst pulse slack was 0.000 ns. Review 29 critical CDC findings including both HBM reset inputs and R1 ready, 35 unclocked pins, 883 constant-clock endpoints, one pending pulse check and 130 R1 RAM warnings. Follow the [HDK reset and implementation checks](docs/research/R1_HBM32.md#vivado-qualification) before packaging. No new AFI, board inference or physical training yet.

The [standalone tile](docs/research/R1_TILE.md) combines local storage with three dot formats and a fused forward LSE branch. Read its timing and power assumptions before extrapolating. It does not execute the full B1+B2 trainer.

## Previous handoff · 17 December 2026

### Local candidate for the next F2 build

Read [R1 local qualification](docs/research/R1_LOCAL.md) and use [the offline runner](hardware/r1_local/run.sh). Keep 64 lanes and 14-bit weights. Select R1_SHORT=1 and R1_BUFFERED=1 before staging ref_h0 and explicitly pass H0 during the build. The optimized core saved 7.93% of clocks with bit-identical outputs. The combined AXI simulation saved 36.61% at unchanged traffic and reached 0x2f. Two internal ports overlapped, still on one external bus. No new physical timing, XPM verification or hardware training result. Recheck the real control path and routed timing before packaging. Keep cloud off until the next approved session.

### R1 hardware decision

[Fixed bandwidth comparison](docs/research/R1_FIXED.md) completed. Use 64 lanes for the [F2 integration](docs/research/R1_F2.md). At 64 B/clock the two-decision runs took 151,235,569 and 150,580,185 cycles for 64 and 128 lanes. Both were bit exact with zero DSPs. The 64-lane wrapper passed a separate independent-port memory rehearsal. Scratch in /dev/shm/r1-dec17, using /dev/shm/eml-r1-image and /dev/shm/r1-strong, may be hidden by sandbox namespaces. Use the archived evidence for tests.

**AWS build completed.** The [standalone core](docs/research/R1_VIVADO.md) routed at 100 MHz with +0.582 ns setup and +0.019 ns hold slack and zero DSPs. The standard EC2 builder in us-east-1 terminated. Estimated compute was $0.37 against the $20 first-build allowance. No F2 launch or AFI creation. The [adapter and host](docs/research/R1_HDK.md) passed local checks. The [serialized replay](docs/research/r1_atg_replay.txt) matched both tokens in 289,941,078 clocks. Profile memory stalls before increasing lane count. Scratch logs are in /dev/shm/r1-vivado.

**Physical F2 result.** [Three board runs and GPU measurements](docs/research/R1_CLOUD.md) on the two-decision fixture. Only the 50 MHz R1 / 250 MHz HBM build met timing. All three runs produced 692 and 151649 with the exact traffic count, but status 0xaf includes command denied. Launch to completion took 11.371 s versus 52.28 ms on the 4090. Treat the AFI as diagnostic. The corrected crossing passed the strengthened HDK replay (one write and three reads, previously two and six). It has not run on a board. Both EC2 instances and the RunPod pod were released. The temporary S3 bucket was deleted. The private AFI was retained. A future build should test the command filter and try the 100 MHz R1 clock with the 250 MHz HBM recipe. All 236 failures in the 100/450 build were in the HBM domain. Recheck changed image timing, OCL counts, readback, tokens, traffic and status 0x2f before calling it a pass.

Full GPU SGD took 116.77 ms on three positions. For R1 training reuse the [software block](docs/research/R1_SOFTWARE.md) and [B1+B2 oracle](hardware/eml_training/integrated_b1_b2/board.py). The scalar trainer and byte-LM adapter are separate experiments. Neither supplies a board training time. The local opcode trace identifies SwiGLU as the largest original response wait.

### Delegation preference

For future Codex subagents on this project the user requested interactive HC chats with YOLO enabled. Launch with `hc run --bg --name NAME --cwd "$PWD" -- codex --yolo "TASK"` so the user can attach and steer. For independent cross-reviews when needed, the user requested interactive HC with `claude --dangerously-skip-permissions`. These settings bypass approval prompts and Codex sandboxing. Keep the scope explicit, including the existing hold on paid launches.

### Infinity Information Algebra

Interactive HC agent t6p completed the [isolated prototype](infinity_algebra/README.md). See its [paper](infinity_algebra/RESEARCH_PAPER.md), [benchmarks](infinity_algebra/BENCHMARK_RESULTS.md) and [pole atlas](infinity_algebra/sphere.html). The parent ran the reproduction script and checked the viewer in Herdr. Interactive HC t6t extended [EML context search](infinity_algebra/EML_CONTEXTS.md) and t6s reviewed it. The two-node separation proof uses pair-specific auxiliary functions. It does not establish a universal finite decoder. Reproduce with bash infinity_algebra/verify_eml.sh. Novelty remains open.

## Previous handoff · 16 December 2026

### Resume the R1 hardware work

The implementation is in `50ae313` and the standalone test permission fix is in `ced38df`. Read [the parallel report](docs/research/R1_PARALLEL.md) before comparing designs. The 1.91× cycle ratio uses eight simulated weight ports. The 1.15× figure at the original bandwidth is an estimate. Both refer to a two-decision job.

**First check** the archived evidence with `.venv/bin/python -m pytest -q tests/test_r1_parallel.py`. If the local artifacts below survive, regenerate the report without rerunning synthesis. The verified directory points to the clean rerun. An earlier trace under `/tmp/r1-scale/all/out.bin` dropped a layer when temporary storage filled. Exclude that trace from comparisons.

```bash
set -o pipefail
source /tmp/eml-wide/env
.venv/bin/python -m hardware.r1_parallel.evidence /tmp/r1-scale/verified \
  /tmp/r1-strong/paged /dev/shm/r1-strong/gold.json | cmp - docs/research/r1_parallel.json
```

If scratch files have expired, follow [the reproduction steps](docs/research/R1_PARALLEL.md#reproduce-locally). Keep inference multiplier-free and use only HC for delegated work. The user reported a quota increase to 24 F-instance vCPUs in US East (N. Virginia). Continue locally pending an explicit decision to launch a paid instance.

**Next experiment** replay the same two decisions with shared attention and two banks (64 lanes), then four banks (128 lanes), limiting both to 64 aggregate weight bytes per clock. The standalone bank fixture already models this cap. Add it to the system memory driver before comparing end-to-end cycles. Require identical layer and logit hashes, ordered tokens, fully drained queues and zero mapped DSPs. Record memory stalls and resource counts before choosing a board configuration.

### Prior work and local artifacts

The latest [parallel R1 experiment](docs/research/R1_PARALLEL.md) combines shared attention through 4,096 positions, four value channels and four 32-lane banks. Reproduce via `hardware/r1_parallel/run.sh`. The [evidence](docs/research/r1_parallel.json) distinguishes the eight-port replay from the fixed-bandwidth estimate. Next measure clock and sustained bandwidth with realistic memory arbitration, then profile the remaining 63.1M non-bank clocks. No cloud instance was launched.

The [autonomous R1 system](docs/research/R1_SYSTEM.md) and [full-block benchmarks](docs/research/R1_SOFTWARE.md) provide the baselines. The paged RTL build combines the scheduler, executor, 32-lane bank and external KV interface. The pinned checkpoint is under `/tmp/eml-r1`, the stripe files under `/dev/shm/eml-r1-image` and the paged simulation under `/tmp/r1-strong/paged`. Use the archived JSON as the durable record. Beyond 4,096 visible positions, the serial fallback still costs 320 reads per historical position per head. Verify the mapped memory ports, board constraints and timing before quoting hardware speed. Physical access remains deferred.

Start with the [HBM experiment](docs/research/QWEN_HBM.md), [timing evidence](docs/research/QWEN_HBM_TIMING.md) and [roadmap](docs/research/INFERENCE_ROADMAP.md). The [tagged activation and MAC study](docs/research/QWEN_REUSE.md) uses the same two read ports for both arithmetic designs. Reproduce with [compare.sh](hardware/qwen_hbm/compare.sh). The [four-position EML bank](docs/research/QWEN_TILE.md) now shares weights and paired exponential tables. Keep inference multiplier-free. Use [tile.sh](hardware/qwen_hbm/tile.sh) for reproduction. The corrected temporary run is under `/tmp/eml-tile/final`. Use its trace0 and trace1 SAIF files with the [matched flow](docs/research/QWEN_TILE_TIMING.md) when Vivado is available. The [queue and 64-lane comparison](docs/research/QWEN_WIDE.md) is complete locally. Use [wide.sh](hardware/qwen_hbm/wide.sh) and `/tmp/eml-wide` for its evidence. The 64 lanes accelerate prefill only. The [fast variant](docs/research/QWEN_FAST.md) uses short DMA chunks and a formally checked normalized aligner. Reproduce with `hardware/qwen_hbm/wide.sh /tmp/eml-qwen /tmp/eml-prepacked /tmp/eml-fast all fast`. Decode reached 30.11 products per cycle under ideal memory. Prioritize weight bandwidth and real memory traces before adding lanes. Physical throughput, power and timing closure are open. Keep execution local. No RunPod or cloud launch is required for simulation.

### Resume locally

- [Chat and training tradeoffs](docs/research/EML_CHAT.md) covers the native 100M greeting failure, the correct Qwen greeting, and the CPU speed measurement. Run `.venv/bin/python -m experiments.eml_lm_scaling.eml_chat hi` for the native model. The frozen projections are for inference only.

- [Reproduction script](hardware/qwen_hbm/run.sh) covers image conversion, simulation, inference and synthesis. Temporary files may still be present in `/tmp/eml-prepacked` and `/tmp/eml-hbm`. The original run used separate directories. A fresh run puts the image under the work directory. For the temporary Verilator install, source `/tmp/eml-vlt/env` if present.
- Review the [weight image contract](docs/research/QWEN_PREPACKED.md). Treat results as provisional until the bank reports done. Drain on AXI faults before resetting. The integrated projection replay uses isolated attention on the host. The separate CPU prepacked parity check intentionally preserves the old shared scale for comparison.

- See the [offline runner](experiments/eml_lm_scaling/run_qwen_integer.sh) and [evidence checks](experiments/eml_lm_scaling/qwen_evidence.py). Check the SHA before reusing the temporary checkpoint directory. Weight files and simulation binaries stay out of Git.
- Use the default isolated attention path for new results. Only the original packed-prefix and single-stream replays explicitly enable shared scale selection. Preserve the [legacy bandwidth study](docs/research/LANE_ARRAY.md) as a separate experiment.
- The [toy V4.1 study](docs/research/V41_DEEPSEEK_EML.md) covers mechanisms with synthetic weights. The V4.1 study uses no pretrained V4.1 checkpoint. For prior Qwen floating-point baselines see [the conversion report](docs/research/QWEN_EQUIVALENCE.md).
- Use only HC for delegation. Claude ran into its usage limit during the hardware work. Independent HC Codex review confirmed the 55 decisions and both array sweeps and identified the masked precision issue.

### Suggested skills

Use the handoff skill to refresh session notes. The local multi-agent debate skill may help with independent design review if its workflow is compatible with HC-only delegation.

## Historical release, 2026-12-14 (v2.0.0 Release — Track B1+B2 Zero-Multiplier Training Silicon, Track B3 100M-Parameter EML-LM Chinchilla Scaling Law, AWS F2 FPGA Architecture & 12 Real-World Products)

### 1. What Was Built, Cross-Audited & Verified (`Claude + Codex/GPT + Gemini Neon`)
- **Track B1 — On-Chip Backward EML Adjoint + Shift-Only AdamW + Fused-LSE RTL (`hardware/eml_training/`, `DSP48E2 = 0`, `MULT18X18D = 0`):**
  - `b1_claude_lns_backward`: Signed-LNS / `URAM288` tape core (`CPI = 1.0039`, `70.42 MHz` routed on `ECP5-85F`, `5,120/5,120` bit-exact `CXXRTL` words across 40 steps, `7.92x` loss drop, `2.01e-6` grad rel err vs `fp64`; `left == right` URAM collision fixed by Gemini Neon `t4n`).
  - `b1_gpt_barrel_backward`: Binary32 `24`-ctx Barrel-SIMD `URAM288` core (`10,766` LUTs, `103,168/103,168` bit-exact words across 32 steps, `22.11x` loss drop; 6-stage pipelined & Gate-0 hardened by Gemini Neon `t4m`).
  - `fused_lse_unit` (`eml_fused_signed4_lane.v`): `2,203` LUTs/lane (projected `364` lanes on `VU47P`), `47.22 MHz` routed on `ECP5-85F`, **`42.46x` simulated cycle ratio** against an atomic EML proxy (widened to `D_in = 4,096` by Codex `t4h`).
- **Track B2 — `460 GB/s` HBM2 AXI4 Burst Streamers + Integrated B1+B2 Trainer (`hardware/eml_training/`, `DSP48E2 = 0`):**
  - `b2_claude_hbm_streamer`: `8` OoO `ARID`s placing `23,107` bursts / `480,344` interleaved beats into `URAM288`, `0` `4 KB` violations across `1,023,810` beats, `>= 99.98%` compute overlap (6 edge-case defects fixed by Codex `t4h`).
  - `b2_neon_hbm_ring`: `SLR0`-anchored 3-SLR broadcast + reverse gradient all-reduce ring (`647` Laguna SLL wires/boundary = `2.81%`, `18,432/18,432` bit-exact words; `W`-before-`AW` deadlock fixed by Codex `t4d`).
  - `integrated_b1_b2` (`eml_hbm2_b1_b2_trainer_top.v`): `16` full 2-tile HBM2-resident steps (`262,144` HBM words/step -> `0` mismatches, `16.65x` loss drop, `4.71e-6` grad error vs `fp64`).
- **Track B3 — `504`-Checkpoint `25K..100M` `EML-LM` Chinchilla Scaling Law (`experiments/eml_lm_scaling/`, [EML_LM_TRACK_B_SILICON_AND_SCALING_LAW_PROOF.md](experiments/EML_LM_TRACK_B_SILICON_AND_SCALING_LAW_PROOF.md)):**
  - **Campaign I (`252` GPU ckpts, `$3.02`)**: Proved `1.4e-7` median `ShiftAdamW` parity across `84` pairs (`25K..100M`) while uncovering naive outer-`ln` `Signed4` Gibbs delocalization (`100.0%` of `Q/K` and `99.9999%` of `up` gradients below `eps_AdamW` at `100M`) and `AdamW` uniform-sign gauge cancellation.
  - **Campaign II (`252` GPU ckpts, `$1.46`, `25K..100M`, `D <= 1,048,576`)**: Introduced zero-multiplier hyperbolic sinh-difference `LogMuP_PureEML_LM` (`0` `*` ops structurally verified in `EmlDag` to `<= 8.3e-15`, `Q8.24` non-saturating `w <= 3.3` on Mode-2 hardware):
    - `LogMuP_PureEML_LM`: $L(N,D)=1.4796+1.9563/N^{0.1853}+45.3345/D^{0.3046}$ ($R^2=0.9766$, `100M` holdout RMSE `0.0376` nats at `D=1.05M`).
    - `LogMuP_PureEML_LM_ShiftAdamW`: $L(N,D)=1.5529+2.0328/N^{0.1890}+59.1996/D^{0.3322}$ ($R^2=0.9814$, `100M` holdout RMSE `0.0306` nats at `D=1.05M`).
    - **Hardware `ShiftAdamW` Equivalence**: $\Delta\alpha=+0.00371$, paired-seed 95% CI $[-0.0195, +0.0349] \subset [-0.05, +0.05]$ (`within_margin = true`, wins `47/84` pairs).
    - **Three-Family Independent Audits Archived**: `experiments/eml_lm_scaling/debate/{r1_*,r2_*,r3_claude_independent_b3_audit.json}` (all `CA-CLAUDE-B3-1..4` caveats reconciled in `generate_b3_calibration.py` and the master report).
- **AWS F2 FPGA (`hardware/eml_fpga/`) & 12 Real-World Products (`EML-based Products/`):**
  - `champion_v2_afi` + `aws_f2_v2` shell (`36/36` tests): `15x-19x` faster & `~6x` cheaper/hr on `33+`-bit 3D RTX/physics/syzygies vs RTX 4090.
  - Added 6 new cross-audited products (`eml-syzygy-sensor`, `eml-safety-foundry`, `eml-fhe-zk-accelerator`, `eml-matter-phototherapy`, `eml-translinear-analog`, `eml-debate-ensemble`; `12` total) + `.agents/skills/multi-agent-debate-ensemble/SKILL.md`.
- **Verification**: `116 / 116` Track B tests passing; `36 / 36` FPGA tests passing; `0` active RunPod pods (`$4.48` total B3 spend); `0` active AWS EC2 instances.

### 2. Immediate Next Steps for the Next Session
1. **Live AWS EC2 `f2.6xlarge` FPGA Hardware Run**: Check AWS Service Quota case `68835efbbd1f493cace66a4314507701hUE14FCq` (`f2.6xlarge` vCPU increase). Once approved, build the `VU47P` AFI and execute live silicon benchmarks via `scripts/aws_fpga_f2_runner.py`.
2. **Optional High-Token (`10M-100M` tokens) / Tuned Dense Control Extension**: Run a per-rung LR sweep (`2^-11 .. 2^-7`) for `StandardTransformerLM` at `100M` and extend `LogMuP_PureEML_LM` beyond `D = 1.05M` tokens to resolve the `25M` vs `100M` data-starved ceiling.
3. **Shuttle ASIC / Chiplet Tape-Out Track**: Use `hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v` + `integrated_b1_b2/` as the RTL baseline for a `7nm` `16,384`-lane Fused-EML training/inference chiplet (`4.9x` lower energy, `3.6x` lower cost than GPU Tensor Cores).

---

## Previous, 2026-12-13 (v1.6.0 Release — Pure-Rust/Vulkan `fp64` DAG-`TreeN` Engine, 3-Layer Math IR & Anti-Circle Rules, Four-Track 4D General Relativity Spacetimes, and Materials/Radiation Script of Emergence; 4,382 Lean 4 Declarations, `sorry = 0`)

- **Pure-Rust `DagArenaN` / Gödel-Card Core & Zero-Crate Vulkan/CUDA `fp64`/`int64` GPU Engine (`eml-core-rs/`, `eml/tree_n.py`, `lean/EML/TreeN.lean`):**
  - Ported core `BigUint` Cantor pairing, compact $O(D\log D)$-bit `dag_godel` & multi-output $N$-variable `dagn_godel` (`i`: 193 bits vs 79,400 tree bits; `π`: 233 bits vs 1,270,375 tree bits), Gate-0 cut-exact kernel (`L(-1) = -πi`), SplitMix64 signed `value_key` dedup fix (eliminating FNV-1a MSB sign collisions), `GodelCardDeck` miner, and cross-model bitset DAG commonality miner to pure-`std` Rust (`19/19` release tests, `0` warnings).
  - Built zero-crate `dlopen` GPU engine (`eml-core-rs/src/gpu.rs`) supporting **Vulkan 1.2+ `fp64`/`int64` compute** (verified live on discrete `AMD Radeon Graphics (RADV NAVI14)` — 72–81µs warm dispatch, 38.7M SplitMix64 keys/s, topological wavefront `fp64` DAG evaluation, fused Cartesian frontier join, and GPU-resident multi-step `rollout_dagn`) + **CUDA Driver/NVRTC PTX** + **CPU SoA** fallback; proved arbitrary-$N$ semantics in [TreeN.lean](lean/EML/TreeN.lean) (`sorry = 0`).
- **3-Layer Math IR, 4 Anti-Circle Governance Rules, Semantic Decompiler, Variational Science Compiler & Blind GPU MITM Decoder (`eml/{math_ir,anti_circle,compiler_pipeline,decompiler,lagrangian_compiler,ir_mitm_decoder}.py`, `lean/EML/DiscoveredMathRun.lean`):**
  - Implemented Layer-1/2/3 Math IR, Rules 1–4 (novelty vs rewrite basis, sub-linear DAG compression, multi-algebra transfer probes, differential-transcendence `IMPOSSIBLE_INFINITE_SIZE` refusal), upgraded $O(D)$ 3-var/spinor semantic decompiler, and variational Lagrangian/tensor science compiler (`10` Physics/Chem/Bio models -> `11,983 -> 10,084` shared gates).
  - Recovered **`32/32` (`100%`)** blind probe-only Math (`16/16`) and Physics/Chem/Bio (`16/16`) targets up to 314 raw EML gates on Radeon Vulkan (`1.30e-15` max held-out error).
  - Proved **`35` theorems (`30` Anti-Circle-admitted laws + helpers, `sorry = 0`)** in [DiscoveredMathRun.lean](lean/EML/DiscoveredMathRun.lean), discovering noncommutative $M_2(\mathbb{C})$ symmetry-breaking (`14` matrix-surviving vs `3` Zassenhaus commutator-sensitive EML laws).
- **Four-Track 4D General Relativity Spacetime & Quantum-Horizon Formal Suite (`129` Lean 4 Theorems across 4 New Modules, `sorry = 0`, 110-Digit Checks $< 10^{-80}$):**
  1. **Charged Cosmological, Black-Bounce & Horizon Bose–Fermi Dualities ([GRQuantumIdentities.lean](lean/EML/GRQuantumIdentities.lean), `39` theorems):** 4-plane sectional decomposition, Reissner–Nordström–de Sitter Weyl cancellation at $r = 2q^2/s$, two Simpson–Visser throat mass-elimination syzygies ($2\mathrm{Ric}^2 - R^2 = 4/a^4$ and $3K - 3R^2 + \frac{4}{a^2}R = 16/a^4$), and a novel **24-gate** Bose–Fermi horizon-doubling EML circuit (down from `91` gates, `3.79×`).
  2. **4D Rotating Kerr & Kerr–Black-Bounce Spin-Angle Spacetime ([GRKerrSpacetime.lean](lean/EML/GRKerrSpacetime.lean), `27` theorems):** Full off-diagonal Boyer–Lindquist `(t, r, χ=cos θ, φ)` derivation of parity-even Kretschmann $K$ and parity-odd Chern–Pontryagin $P = {}^*R R$, proving the holomorphic sixth-power norm collapse $K^2 + P^2 = 144 s^4/(r^2 + a^2\chi^2)^6$, plus **two 4-variable `(b, a, χ, s)` rotating Kerr–bounce ring-throat mass-elimination syzygies** (`2,766 -> 1,807` shared gates on Radeon Vulkan).
  3. **4D Dynamic Toroidal Black-to-White-Hole & Cyclic Wraparound ([GRToroidalBounce.lean](lean/EML/GRToroidalBounce.lean), `28` theorems):** 4-coordinate `(t, u, ϑ, φ)` Painlevé–Gullstrand flow-invariant determinant, one-way white-hole central exit $W$ & conserved dual-entrance azimuthal channels $A, B$, poloidal rim/crown/hole Gaussian curvature sign split, topological genus shift $K_{k=1}-K_{k=0}=4/b^4$, explicit NEC bound $8\pi T_{\mu\nu}k^\mu k^\nu = -2b^2/\rho^4 < 0$, conformal cyclic $a(t)^2$ Weyl scaling, and 32-ray $\mathbb{T}^3$ cyclic Vulkan `fp64` rollout (`1.53e-14` parity).
  4. **4-Coordinate `(t, x, y, z)` Nonlinear Gravitational Waves & Kasner–BKL ([GRWaveBKLSpacetime.lean](lean/EML/GRWaveBKLSpacetime.lean), `35` theorems):** Brinkmann pp-wave raised curvature nilpotency $W^2=0 \implies \mathrm{tr}(DW^2)=0$ (proving $R = \mathrm{Ric}^2 = K = P = 0$) alongside positive $U(1)$ helicity-(2,3) Bel–Robinson super-energy, stiff-matter/vacuum Kasner cubic syzygy $t^4 K = -16 p_1 p_2 p_3$ & Milne flatness equivalence, pole-free real BKL $u$-map invariants, and 1,024-particle Vulkan `fp64` wave-ring rollout (`1,142 -> 337` shared EML gates, `70.49%` savings).
- **Materials, Radiation Chemistry & 5-Rung Script of Emergence (`eml/emergence_script.py`, `experiments/run_materials_radiation_emergence.py`):**
  - Compiled `29` models across Rungs 0–5 (`3,177 -> 2,056` shared gates, `35.28%` reduction), verified bandgap/phonon/Landau/Frenkel-healing/Einstein-laser ($W_{\mathrm{crit}} = 1/3$) curves and 4-Act witness motifs (with unitary phase as strict negative control), and executed a 1,024-trajectory Radeon Vulkan `fp64` phase diagram mapping Rung-4 Eigen's Epistemic Error Catastrophe ($\mu_{\mathrm{crit}} = \frac{\ln\sigma}{L} \approx 0.1094$) $\longrightarrow$ Rung-5 Proof-Carrying Autopoietic Matter-Compute Closure (`251` Phase-III trajectories, `8.70e-14` recurrence parity).

---

## Previous, 2026-12-11 (v1.5.0 Release — RH/Lagarias Domain & Abundancy Theorems, Wave/Phase & Buffered Argon RTL, and Portfolio Kill-Test Audit; 4,153 Lean 4 Declarations, `sorry = 0`)

- **RH & Lagarias Formalization & Domain Regression (`EML.RHDomainCheck`, `EML.RHLagariasBounds`, `experiments/rh_divisor_filter.py`):**
  - Formally proved `divisorT_three_two_undefined` and `compact_assertion_false` (`¬ RH_EML`) in [RHDomainCheck.lean](lean/EML/RHDomainCheck.lean): at $n=3, d=2, j=1$, the shifted root summand $1 + e^{-3\pi i} = 0$ hits the compact adder's logarithm singularity (invisible to 40-digit float probing away from $n=3$), while the separate EML program in `EML.Programs.rh_program_iff` remains defined for all $n \ge 1$.
  - Proved explicit sufficient positivity theorems for `lagariasProgramTree` in [RHLagariasBounds.lean](lean/EML/RHLagariasBounds.lean): `program_positive_of_shifted_log_bound` ($\sigma(n) \le A + e^\gamma n \log A$ with $A = \log n + \gamma$), `program_positive_of_sigma_le_three_mul` ($\sigma(n) \le 3n$ for $n \ge 1024$, covering $3 \cdot 2^k$ for $k \ge 9$), `program_positive_of_bounded_abundancy` (cutoff $\exp(\exp(C/e^\gamma)-\gamma)$ for $\sigma(n)/n \le C$), and `program_positive_of_record_bound` (monotone record-transfer across intervals).
  - Verified all $2 \le n \le 1{,}000{,}000$ in Arb ball arithmetic (`experiments/rh_divisor_filter.py`), including the 17-record interval sweep from $7{,}124$ to $1{,}000{,}000$.
- **Wave/Phase EML & Buffered Neighbor-List Liquid-Argon RTL (`eml/verlet_compile.py`, `experiments/wave_*`, `experiments/nonlinear_wave_eml.py`, `experiments/argon_*`):**
  - Compiled 4,096-step discrete lattice phase advances onto the 4-lane EML RTL ([wave_phase_eml.py](experiments/wave_phase_eml.py)): native wrapped-phase `eml(i*θ, 1)` takes **1 gate / 115 cycles** with **`1.36e-7`** worst error vs **85 gates / 3,379 cycles** and **`1.12e-3`** error (`8,200×` worse) for repeated squaring.
  - Demonstrated Fourier wave propagation + EML nonlinear Lennard–Jones force corrections on a 64-particle ring ([nonlinear_wave_eml.py](experiments/nonlinear_wave_eml.py), cutting 8%-strain error from `36.0%` to `0.0192%` and reproducing second-harmonic generation `21.227%` vs `21.233%` reference, bit-exact on 4-lane RTL replay).
  - Measured local linear-force lifetime in 108-atom liquid Argon ([argon_linear_lifetime.py](experiments/argon_linear_lifetime.py)) and built a BRAM-backed buffered neighbor-list Argon force RTL core ([argon_trajectory.sv](experiments/argon_trajectory/argon_trajectory.sv)) that cuts 700-step simulated clocks by **30.3%** (`17,379,201 → 12,115,258`, `1.43×` at equal clock) while matching every atom's position and velocity bit-for-bit across all 700 steps (`9,067` estimated logic cells, `218` DSP48E1, +6 BRAM36; physical routed $F_{\max}$ unmeasured; historical uninitialized-ROM caveats preserved in `argon_resident`).
- **Portfolio Kill-Tests, Pre-Registered `eml-certify` Phase 0 Audit & `ERRATA` E-006:** Published alongside [MonotoneIntervals.lean](lean/EML/MonotoneIntervals.lean) (`10/10` exact positive-real intervals), bringing the tracked Lean 4.19.0 corpus to **4,153 declarations across 127 modules** (`sorry = 0`, standard axioms `{propext, Classical.choice, Quot.sound}` only).

---

## Previous, 2026-12-09 (Product Kill-Tests, Amy-15 Quantum Desk Check & Pre-Registered `eml-certify` Audit -> Rule 2 `INSUFFICIENT_EVIDENCE`)

### 1. Executive Summary & Verdicts (Zero GPU Dollars Spent, Blinding 100% Intact)
This session ran equal-footing kill-tests across the EML product portfolio, corrected every red-team discrepancy found by independent Claude/GPT audits, executed a zero-compute primary-source quantum desk check, and completed a formally pre-registered, OpenTimestamps-anchored Phase 0 audit of `eml-certify` on real LLM kernel repos (`Liger-Kernel`, `Unsloth`, `vLLM`, `SGLang`):

| Track / Product | Verdict | Key Verified Evidence | Artifact |
|---|---|---|---|
| **A. `eml-certify` (Compiled-Kernel Numerics CI)** | **Rule 2: `INSUFFICIENT_EVIDENCE`** (`max_allowed_outcome = OSS_OR_BLOG_ONLY`, `$0` GPU spent) | Isolated Blinded Curator mechanically vetted all **69** Commit A2 candidates (`35` bug + `34` control across `Liger`/`Unsloth`/`vLLM`/`SGLang`, 2023–2026): only **`3 / 10`** eligible B1–B5 bug pairs (`3/15` primary Triton, `0/20` conditional `vLLM`/`SGLang`/`fp8.py`) and **`1 / 5`** eligible accepted controls (`1/3` primary, `0/31` conditional). **40/40** dev-set + scorer + mining tests pass. | [PHASE0_CURATOR_INSUFFICIENT_EVIDENCE_REPORT.md](EML-based%20Products/eml-certify/PHASE0_CURATOR_INSUFFICIENT_EVIDENCE_REPORT.md) · [PHASE0_RULE2_VERDICT.json](EML-based%20Products/eml-certify/PHASE0_RULE2_VERDICT.json) |
| **B. Fault-Tolerant Quantum Synthesis (`B2`)** | **PARKED** (`$0` compute) | Fixed `T + T†` miscount (`18 T` EML vs `18 T` `Qiskit + PyZX 0.10.9` — exact `20/20` saturated tie; `Qiskit+PyZX` `8.5×` faster; `QFT_3` fails rounding at `f=0.9245`). Primary-source **Amy-15** ancilla-free desk check (`arXiv:1903.10477` + `arXiv:2402.14396`): `PyZX = 1,522 T`, `PyZX+TODD = 1,344 T` (`11.70%`), best SOTA = `1,213 T` (`20.30%`), **73.1%** (`226/309`) from global 12–24q `GF(2^k)` factorizations; the 12 non-`GF` circuits have only **`7.72%`** (`< 10%`) headroom. | [QUANTUM_DESK_CHECK_AMY15.md](EML-based%20Products/eml-quantum-circuits/QUANTUM_DESK_CHECK_AMY15.md) · [killtest_b2_ft_tcount.py](experiments/killtest_b2_ft_tcount.py) |
| **C. `eml-fast-bilinear`** | **GATED** (requires real prover profile first) | Standalone kill-test plan frozen: `< 1.10×` end-to-end prover speedup (`< 9.09%` wall-time saving) kills commercial track. Lean proves **11** bilinear kernels (`cmat2_21mult` & `quat_8mult` pending); literature check (`Makarov 1986` = 22 commutative `3×3` vs Laderman 23) + real prover profile precede any new Lean work. | [KILLTEST_PLAN.md](EML-based%20Products/eml-fast-bilinear/KILLTEST_PLAN.md) |
| **D. Killed Tracks (`Kill-Tests A, A2, B, C`)** | **KILLED** | Digital CMOS AI chip, ZK single-table EML (`0.01×–1.01×`), NISQ `{CX, U3}` synthesis, and continuous soft-DAG Complex-EML symbolic regression (`0/12` OOD vs `Real-GP` `8/12`). `MonotoneIntervals.lean` (`sorry = 0`, `10/10` exact `1.000×` on positive reals) kept as research-only (decoupled from `eml-certify` since positive-only with no FP rounding model). | [EXPERIMENT_EML_KILLTEST_REPORT.md](EXPERIMENT_EML_KILLTEST_REPORT.md) · [MonotoneIntervals.lean](lean/EML/MonotoneIntervals.lean) |

### 2. Pre-Registration Chain of Custody (`sachmeetsb/eml-certify-prereg` — PRIVATE Repo)
All protocol locks and receipts live in the separate **PRIVATE** repository `https://github.com/sachmeetsb/eml-certify-prereg` (local mirror in scratch; **public `ExperimentEML` `origin` was never pushed**):
1. **Commit A0 (`7c2aff19380d9d5d68721aaf583c7bbfb8215a1d`, OTS-stamped):** Frozen rules, narrowed `20/13` strict pool (`mining_dryrun_counts.json`), `mining.py`, `score_audit.py`, and Rule 1–7 unit tests ([COMMIT_A0_SHA.txt](EML-based%20Products/eml-certify/COMMIT_A0_SHA.txt)).
2. **Commit A1 (`59b71d871468233bf663bac04bcae763b6403192`, OTS-stamped):** Compiled-kernel adapter (`kernel_adapter.py`), Baseline 1 (`upstream_tests` + `random_20seed`), Baseline 2a (`equal_scope_float64`), Baseline 2b (`MPFR 4.2.2`), and `29/29` disjoint dev-set tests ([COMMIT_A1_SHA.txt](EML-based%20Products/eml-certify/COMMIT_A1_SHA.txt)).
3. **Commit A2 (`ec653bf373a38e1830b9c06d4d26678d9841b308`, OTS-stamped):** Pre-mining amendment fixing every GPT & Claude review blocker (logged in [DEVIATIONS.md](EML-based%20Products/eml-certify/DEVIATIONS.md)):
   - B2 wrong-sign/limit NEVER exempted for `|x| > 20` (`-32` vs `+32` at `tol=0` fails B2);
   - Exact Arb `exp()` up to `65504` (`log(1+exp(1024))-1024` resolves cleanly to `0.0` at 256 bits);
   - Separate `input_dtype`, `output_dtype`, and `fp8_overflow_mode in {"ieee_nan", "saturate"}`;
   - D1 safe domain (`|x| <= 65504`, B3 `<= 20`, `grad_out = 16384.0`) + conditional `bwd_atol_per_unit_grad=False`;
   - D2 two-input `act(a)*b` (`b in {1, -1, 0.5}`, `da` B4); D3 `randn(σ=1.0)` + `NOT_RUN`/`CRASH` Baseline 1 status;
   - D4 MPFR 4.2.2 forward+backward oracle cross-check (`512->1024->2048b` escalation — empirically verified `698,922` points with `0` disagreements, and caught a real 266-bit-deep `bf16` subnormal Table-Maker's Dilemma `tanh(3*2^-133)*0.5` where Arb escalated to 512b and beat fixed-256b MPFR);
   - D5 `< 5s` warm disk/memory Arb cache + exact `float64` identity fast-path; D6 `B5_UNSUPPORTED` on clean strided rejection;
   - D7 180-day same-file bug-fix control exclusion + bounded `CTRL_MAX_DATE`; D8 opaque `sealed_wrappers/pair_XX_{A,B}.py` + headless GPG + hardened `score_audit.py` (duplicate/overlap/`>10+5` rejection, finite `>0` timings, manifest check, `blinded` defaulting `False`, `12` unique `scored_kernel_ids` before `KILL`).
   - Verified: **`40 passed in 100.97s`** (`.venv/bin/pytest -v "EML-based Products/eml-certify/test_score_audit.py" "EML-based Products/eml-certify/test_commit_a1_devset.py"`).
4. **Phase 0 Rule 2 Result (`6777f4c17c630c082095baf41e09e8adf5183e6d`):** Independent Blinded Curator report + `score_audit.py` JSON verdict (`Rule 2: INSUFFICIENT_EVIDENCE`, `$0` GPU spent).

### 3. Commercial Takeaway & Immediate Next Options for Next Agent / Owner
- **Core Empirical Finding:** Across `Liger-Kernel`, `Unsloth`, `vLLM`, and `SGLang` over ~4 years (2023–2026), pure-Python/Triton elementwise activation files had only **3** genuine numerical bug-fix commits (`B1–B5`) total (`0/20` in conditional `vLLM`/`SGLang`/`fp8.py`, where `7` were dynamic/block-scaled FP8 or GEMM reductions and `6` were C++/CUDA `torch.ops._C`/`sgl_kernel` dispatch). Standalone commercial validation for pure-elementwise Python/Triton activation verification is NOT supported by historical defect density.
- **Clean Next Choices (No Active Pods, No Background Tasks, `$0` Ongoing Spend):**
  1. **Share Rule 2 Curator Report with Claude/GPT** for post-mortem alignment before choosing the next commercial bet.
  2. **Ship `eml-certify` strictly as OSS / technical blog** (respecting Rule 2's `OSS_OR_BLOG_ONLY` cap; optionally run a clearly non-commercial exploratory scan of HEAD kernels).
  3. **Pivot commercial scope** to where actual LLM kernel numerical defects concentrate (C++/CUDA kernels + reductions / block-scaled FP8 / `torch.compile` Inductor under a brand-new v3 protocol) OR focus on a non-certify track (`eml-fast-bilinear` prover profiling per [KILLTEST_PLAN.md](EML-based%20Products/eml-fast-bilinear/KILLTEST_PLAN.md)).
- **Workspace Hygiene Note:** Unrelated dirty working-tree files from other local tracks (`exp32`–`exp40`, `runpod_bundle*`, `lean/EML/BigDagLaws*`, `eml-core-rs/`, `rtl/` width-tightening, `.cursor/`) were deliberately left unstaged and untouched in this commit. `main` remains local-only (unpushed to public `origin`).

---

## Previous, 2026-12-06 (v1.4.0 Master Handoff — Public Research Suite + 4,077 Lean 4 Declarations, `sorry = 0`)

### 1. Public Research Milestones Shipped Across This Session (`v1.1.0` → `v1.4.0`)
- **`v1.1.0` (Standalone Engineering Products Upgrade):**
  - `eml-certify` v1.1.0: 256-bit Arb IEEE-754 continuum rounding/ULP (`fp64`/`fp32`/`bf16`/`fp16`), exhaustive all-codepoint `bf16`/`fp16` audits, piecewise Chebyshev & Cody–Waite `exp` synthesis (C99/Triton), live GCC differential verification, reusable CI gate (`23/23` pytest).
  - `eml-fast-bilinear` v1.1.0: 13 depth-1 kernels (`Sym_4` `64→44`, `3×3` `27→23` synced), **Circom 2.2.3** & **Arkworks 0.5** compiled (`335 → 197` BN254 R1CS constraints, `-41.19%`), **Yosys 0.69** Xilinx synthesis (`Cl(3,0)` `256→96` DSP48E1, `Sym_4` `232→184`, `3×3` `108→94`, `Sym_3` `96→108` honestly noted), `1,640` Icarus Verilog 13.0 + `164k` C99 checks (`45/45` pytest).
  - `eml-integrators` v1.1.0: PyTorch autodiff-HVP `FG-4A` + `EML-5S` MLIP & ASE drivers, Qiskit/PennyLane Trotter adapters (`EML-5S` `8.84×` vs Suzuki-4 on 8q TFIM, `3.22×` on 6q Heisenberg), stiff HMC ESS benchmarks, `pyproject.toml` (`17/17` pytest with optional SDKs).
  - Cross-repo synergy briefs written for `eml-chip` and `hardwired-classifier`.
- **`v1.2.0` (Exp 25–29 Five-Frontier Math Discovery Sweep, +54 Lean 4 Theorems → `3,907`):**
  - Exp 25 (`BilinearFrontier.lean`, 4 theorems): `Cl(3,1)` `256→49` (`-80.86%`), `Cl(1,3)` `256→56` (`-78.13%`), `Sym_5` `125→59` / `533` adds (`-12` vs published Khoruzhii–Gelß–Pokutta), `3×3` `23` mults / `84` adds (`PROVED_LEAN4`, Arb residual `0`).
  - Exp 26 (`IntegratorAlgebra.lean`, 2 theorems): **`EML-FG6`** 5-kick 6th-order force-gradient splitting (`1.29e-76` Arb), 215-digit PSLQ closure for `EML-5S`/`EML-6S`, Lean 4 order-4 proofs for `EML-4S` & `FG-4A`.
  - Exp 27 (`SingleOperatorUniversality.lean`, 26 theorems): Systematic 2-arg single-operator leaderboard (nothing beat `exp(x)-ln(y)` at `46`), quotient obstruction proof, `545k` MITM pairs on `-x < 16`.
  - Exp 28 (`exp28_super2x_quantum_speedups_summary.json`): **`Ambainis NE^2`** (`n=9, D=9, Q_E <= 4` → **`2.25×` strict super-2× speedup**) certified over all 512 inputs to `1.36e-74` in 256-bit Arb.
  - Exp 29 (`ComplexityLowerBounds.lean`, 22 theorems): Unconditional Pfaffian/Khovanskii EML circuit lower bounds + formally proved counterexample to legacy 1D Khovanskii bound (`legacy_khovanskii1DBound_counterexample`); GCT Koszul flattenings ($\underline{W}(\mathrm{perm}_3)\ge 14$, $W_{\mathbb{Q}}\le 16$; $\underline{W}(\det_3)\ge 14$, $W_{\mathbb{Q}}\le 20$); Lean-proved minimal circuits `perm_3` (7), `det_3` (8), `perm_4` (20), `det_4` (24).
- **`v1.3.0` (`eml-core-rs/` Pure-Rust High-Speed Core):**
  - Zero-crate Rust `cdylib` (`libeml_core.so`) + Python `ctypes` bridge: `14.7M` EML trees/sec (`48.7×` vs Python), `131.3M` bilinear Z-flip-graph proposals/sec, `335.2M` symbolic stack-VM evals/sec (`27.4×` vs NumPy).
- **`v1.4.0` (Exp 30–32 Three-Conjecture Grand Slam, +170 Lean 4 Theorems → `4,077` Total, `sorry = 0`):**
  - **Exp 30 — 4/3 Held–Karp sTSP Conjecture ([HeldKarp43.lean](lean/EML/HeldKarp43.lean), 86 `PROVED_LEAN4` theorems):** General Held–Karp weak duality, $\beta$-parity-correction ($\beta=1/2 \Rightarrow 3/2$, $\beta=1/3 \Rightarrow 4/3$), exact primal+dual $\mathrm{HK}(G_k)=3k+3$ & $\mathrm{OPT}(G_k)=4k+2$ ($\frac{4k+2}{3k+3} \uparrow 4/3$) + universal $4/3$ bound on $x_{G_k}$ for all metrics, exact integrality of $\mathrm{SEP}(4)$ & $\mathrm{SEP}(5)$, tight universal $10/9$ bound on the Boyd–Carr 6-vertex prism; 2,954-graph + adversarial metric exact rational search ($n=6..15$, 0 counterexamples $>4/3$, exact $n=6..14$ staircase).
  - **Exp 31 — Dales–Żelazko Conjecture & Kania’s $\ell^1(\mathcal{G}, \omega)$ Grigorchuk Bet ([DalesZelazko.lean](lean/EML/DalesZelazko.lean), 58 `PROVED_LEAN4` theorems):** Proved every subexponential radial weight on $\mathcal{G}$ fails the Open Mapping Theorem on $I_0$, while exponential weights $\omega_c(g)=e^{c|g|}$ ($c>0$) have finitely generated $I_0$ ($\|( \cdot )^{-1}\| \le (e^c-1)^{-1}$) and every finite-codimensional maximal left ideal finitely generated; pinpointed the exact open frontier on infinite-codimensional maximal left ideals induced by transcendental spectrum of $T = \delta_a+\delta_b+\delta_c+\delta_d$.
  - **Exp 32 — 1st & 2nd Hardy–Littlewood Conjectures ([HardyLittlewood.lean](lean/EML/HardyLittlewood.lean), 26 `PROVED_LEAN4` theorems):** Formal Hensley–Richards Incompatibility Proof (`hl1_and_hl2_incompatible_of_dense_admissible`), explicit exhaustively verified $H_{447}$ ($k=447 > 446 = \pi(3159)$ mod all 86 primes $p \le 447$) and $\rho^*(20000) \ge 2275 > 2262$, 256-bit Arb singular series including $\mathfrak{S}(H_{447}) \approx 7.1315 \times 10^{339}$ (`rel_rad = 5.52e-75`), and 624.95M-pair C sieve ($x+y \le 50{,}000$, 0 violations).

### 2. Local Branches & Private Sibling Labs (Not Included in Public Releases)
- **`feature/emlc-gate-jump` worktree (`../ExperimentEML-emlc-gate-jump`, commit `7dd907e`):** Domain-guarded binary32 `a^4096` near-1 direct `eml(-Inf, a)` lowering (`6` gates vs `8` stock / `85` squaring; `0` failures at `5e-6` across all 32,737 binary32 inputs; live Verilator `435` vs `563` cycles, `19/19` pytest). Local-only, unmerged.
- **`experiments/lefttosolve/`:** Local Lean 4.19.0 + LTS workspace (untracked in public releases).
- **Private external utilization repos (separate directories, excluded from `ExperimentEML` releases):** `../GrowwOptionsLab` and `../CryptoLab` (including Mumbai GCP paper daemon & memecoin research).

---

## Previous, 2026-12-06 (v1.3.0 — Rust High-Speed Core `eml-core-rs` + Certified Quant Suite `eml-quant`)

- **`eml-core-rs/` (Pure Rust `std`, `rustc 1.98.1`, `cdylib` + Python `ctypes` bridge):**
  - Parallel EML tree frontier: **14.7M trees/sec** (`48.7×` over Python).
  - Parallel bilinear Z-flip-graph: **131.3M proposals/sec** (`2.73M–3.02M` accepted moves/sec).
  - Vectorized symbolic alpha stack-VM: **335.2M bar-evals/sec** (`27.4×` over NumPy).
- **`EML-based Products/eml-quant/` (`9 passed in 3.89s`):**
  - Pillar 1: 256-bit Arb certified branchless C99 Black–Scholes & Greeks (`certified_bs_pricing.h`, `fp64 <= 2.91e-11`, `fp32 <= 1.42e-7`, **6.27M opts/s `fp32`**, **5.94M opts/s `fp64`**, zero tail NaNs).
  - Pillar 2: High-order Heston characteristic-function splitting (`EML-5S` beats Verlet **7,000×** at 16 steps) + stiff HMC calibration (`EML-RKN-4S` `6.32` vs `6.18` ESS/1k grads).
  - Pillar 3: Purged walk-forward + Deflated Sharpe Ratio (DSR) microstructure alpha engine (`N_trials = 8,192`) — cleanly rejects random-walk null (`DSR = 2.04e-33`) and weak-signal regime (`0.341 < 0.755` hurdle), accepts strong interaction control (`1.650 > 0.958`, `DSR = 1.0`).
- Also added [docs/v1_2_0_rick_tweet.md](docs/v1_2_0_rick_tweet.md).

---

## Previous, 2026-12-06 (v1.2.0 — Exp 25–29 Five-Frontier Math Discovery Sweep, +54 Lean 4 Theorems → 3,907 Total)

### 1. Newly Completed Math Frontiers (`Exp 25–29`, Wired into `lean/EML.lean`)
- **Exp 25 (`BilinearFrontier.lean`, 4 `PROVED_LEAN4` theorems, `sorry=0`, Arb residual `0`):**
  - **Spacetime Algebra `Cl(3,1)` (4D Dirac / Relativity):** `256 → 49` mults (**-80.86%**), `div=4` (`EML.BilinearFrontier.cl31_exact`).
  - **Minkowski `Cl(1,3)`:** `256 → 56` mults (**-78.13%**), `div=4` (`EML.BilinearFrontier.cl13_exact`).
  - **`Sym_5 × Sym_5`:** `125 → 59` mults (**-52.8%**), `div=1` ring-generic, C Z-flip-graph shaved 12 expanded additions off published Khoruzhii–Gelß–Pokutta rank-59 seed (`545 → 533`, `EML.BilinearFrontier.sym5_exact`).
  - **General `3×3 @ 3×3`:** `27 → 23` mults, `div=1`, `84` expanded additions vs Laderman's `98` (`EML.BilinearFrontier.mat333_exact`; `< 23` honestly recorded open within 480k-step budget).
- **Exp 26 (`IntegratorAlgebra.lean`, 2 `PROVED_LEAN4` theorems, `sorry=0`):**
  - Discovered & 256-bit Arb certified **`EML-FG6`** (5-kick 6th-order Force-Gradient symplectic splitting, Arb `1.29e-76`, `degree7_quotient_norm = 0.002803`; beats Chin `FG-4A`, `EML-5S`, and `PEFRL` on Kepler `e=0.6`).
  - 215-digit PSLQ closed `EML-5S` weights to exact degree-1/degree-2 algebraic numbers and `EML-6S` `a0..a3` to degree-1 rationals (`EML-O6-9S` no relation through degree 12). Proved algebraic 4th-order conditions for `EML-4S` and `FG-4A` in Lean 4.
- **Exp 27 (`SingleOperatorUniversality.lean`, 26 `PROVED_LEAN4` theorems, `sorry=0`):**
  - Systematic single-operator search: no simple 2-argument elementary operator strictly beat `eml(x, y) = exp(x) - ln(y)` (total basis cost `46`; `swap` and `lower_branch` tie at `46`). Proved swap/lower-branch transport, `neg_eight_domain`, and quotient obstruction (`quotient_no_closed_e`). Screened `545,078` MITM window pairs on the `-x < 16` gap (open within budget).
- **Exp 28 (`exp28_super2x_quantum_speedups_summary.json`, `CERTIFIED_ARB_256B`):**
  - Certified **`Ambainis NE^2`** (`n=9, D=9, Q_E <= 4` → **`2.25×` strict super-2× exact quantum speedup**) across all 512 inputs to `1.36e-74` in 256-bit Arb + Willow routing, plus `EXACT(4,2) AND parity` (`n=6, 2.0×`, `3.02e-75`).
- **Exp 29 (`ComplexityLowerBounds.lean`, 22 `PROVED_LEAN4` theorems, `sorry=0`):**
  - Unconditional **Pfaffian / Khovanskii EML circuit lower bounds** (`eml_circuit_size_lower_bound`, `wilkinson19_requires_size_ge_2`, `wilkinson40001_requires_size_ge_3`, `chebyshev_circuit_lower_bound`, `sin_scaled_no_finite_pfaffian_circuit`) + proved counterexample to the legacy 1D Khovanskii bound (`legacy_khovanskii1DBound_counterexample`).
  - **GCT Koszul Flattening Border-Waring Lower Bounds & Minimal Circuits:** $\underline{W}(\operatorname{perm}_3) \ge 14$ (rank 934) with Lean-proved $W_{\mathbb{Q}}(\operatorname{perm}_3) \le 16$, $\underline{W}(\det_3) \ge 14$ (rank 950) with $W_{\mathbb{Q}}(\det_3) \le 20$, plus `perm_3` (**7** mults), `det_3` (**8** mults), `perm_4` (**20** mults), `det_4` (**24** mults), and rank-1 slice impossibility theorems.

---

## Previous, 2026-12-06 (v1.1.0 Product Suite Upgrade: Tracks 1, 3, 2 Complete): IEEE-754/Exhaustive `bf16` Certification, 13-Kernel ZK/Yosys Bilinear Suite & MLIP/HMC/Trotter Integrators

### 1. Immediate Workspace & Verification State
- **Upgraded Standalone Products (`v1.1.0`, uncommitted in working tree alongside `exp22`–`exp24`):**
  1. **Track 1 — `eml-certify` v1.1.0 (`EML-based Products/eml-certify/`):**
     - Added 256-bit Arb IEEE-754 continuum rounding & ULP certification (`fp64`, `fp32`, `bf16`, `fp16`) and exhaustive all-codepoint `bf16`/`fp16` audits (`fp_certification.py`, `EXHAUSTIVE_BF16_ARB_256B` / `EXHAUSTIVE_FP16_ARB_256B`).
     - Added piecewise Chebyshev (`synth-piecewise`) and Cody–Waite range-reduced `exp` (`synth-exp`) synthesis emitting C99 + Triton, live GCC differential verification, and reusable CI gate (`examples/eml-certify-ci.yml`).
     - Verified: **23 passed** in `test_eml_certify.py`, `8/8` `builtin` certified, v1.1.0 wheel verified.
  2. **Track 3 — `eml-fast-bilinear` v1.1.0 (`EML-based Products/eml-fast-bilinear/`):**
     - Synced `sym4_matmul_44mult` (`64→44`, `div=1`, beats Strassen 49) and `mat333_23mult` (`27→23`, `div=1`) across Python, C99, and Verilog-2001 (**13** depth-1 kernels total).
     - Exported & compile-verified **Circom 2.2.3** (`zk/circom/eml_fast_bilinear.circom`) and **Arkworks 0.5** (`zk/arkworks/eml_fast_bilinear.rs`) gadgets + pure-Python **BN254 R1CS** verifier (`335 → 197` nonlinear constraints, **-41.19%**).
     - Ran real **Yosys 0.69 Xilinx 7-series synthesis** (`yosys_synthesis_report.json`): `cl30_21mult` (`256→96` DSP48E1), `sym4_matmul_44mult` (`232→184`), `mat333_23mult` (`108→94`), and honestly documented `sym3_matmul_18mult` (`96→108` due to intermediate bit-width growth).
     - Verified: **45 passed** (`44 passed, 1 skipped` in sandbox), **164,000** C99 (`-Wall -Wextra -Werror`), **1,640** live Icarus Verilog 13.0 checks across all 13 modules.
  3. **Track 2 — `eml-integrators` v1.1.0 (`EML-based Products/eml-integrators/`):**
     - Added PyTorch autodiff-HVP `FG-4A` + `EML-5S` MLIP integrator & ASE-compatible drivers (`mlip_integrator.py`), Qiskit/PennyLane `ProductFormula` Trotter adapters (`trotter_adapters.py`), `pyproject.toml` (`v1.1.0`), and `benchmark_mlip_and_hmc.py` (`v1_1_benchmark_results.json`).
     - Benchmarks: `N=64` periodic MLIP (`EML-5S` `6.69e-6` RMS dE at `dt=0.025`, `FG-4A` `2.29e-5` with 161 force + 80 HVPs); stiff HMC (`EML-5S` leads 10D anisotropic Gaussian at `9.88` ESS/1k grads); Quantum Trotter (`EML-5S` beats Suzuki-4 by **8.84×** on 8q 2D TFIM and **3.22×** on 6q Heisenberg).
     - Verified: **17 passed** with real ASE 3.30.0 / Qiskit 2.6.3 / PennyLane 0.45.1 (**14 passed, 3 skipped** in base `.venv`), C99 `-Wall -Wextra` clean.
  - **Combined Product Pytest Suite:** **81 passed, 4 skipped** in `55.42s` (sandbox); all 5 products verified via `EML-based Products/verify_all_products.py`.
  - **Cross-Repo Synergy Briefs Written:** `/home/sachmeet/Documents/Kartar/Opportunities/eml-chip/EXPERIMENTEML_V1_1_SYNERGIES.txt` and `/home/sachmeet/Documents/Kartar/Opportunities/hardwired-classifier/EXPERIMENTEML_V1_1_SYNERGIES.txt`.

---

## Previous, 2026-12-04 (v1.0.1 + Plays 0, 1, 2 Complete): 23/23 Arb Quantum Speedups (n=3..6), 11/11 Bet-2 Bilinear Records (`Sym_4` 44 mults) & Live Icarus Verilog RTL Simulation

### 1. Immediate Workspace, Verification & Infra State (Start Here)
- **Release & Products (`v1.0.1`, Zenodo DOI `10.5281/zenodo.24827580`):**
  - Five standalone, runnable real-world product packages live in `EML-based Products/` (`eml-integrators`, `eml-fast-bilinear`, `eml-certify`, `eml-qec-scheduler`, `eml-quantum-circuits`), all verified via `.venv/bin/python "EML-based Products/verify_all_products.py"`.
  - GitHub (`origin`) + Radicle (`rad:z4Mra8zTE9Yt5jdhz9M8hjpkGnypT`) + Live Atlas (`https://eml-atlas.exe.xyz`) synced with the latest commits.
- **Verified Checks (All Passing):**
  - **Pipeline:** `.venv/bin/python -u experiments/exp21_next_plays.py` → exit `0` (`11/11` Bet-2 schemes, `23` Arb-certified quantum speedups, `0` remaining `C6` float-only classes).
  - **Live Verilog-2001 RTL Simulation (`iverilog 13.0` via `nix shell nixpkgs#iverilog`):** `RTL_VERIFY_OK modules=11 total_scalar_checks=1400` + C99 parity `C99_VERIFY_OK total_scalar_checks=140000` (`gcc -O2 -std=c99`).
  - **Lean 4 (`lake v4.19.0` at `~/.elan/bin/lake`):** `116` `.lean` files, **`3,853` formal declarations (`3,837` theorems + `16` lemmas), `sorry=0`, custom axioms `=0`**.
  - **Python Test Suite:** `38 passed` across `test_next_plays.py`, `test_monogate_inspirations.py`, `test_all_four_bets.py`, `test_unnamed_quantum_discovery.py`, `test_atlas_server.py`, `test_discover_new_math.py`, `test_algo_discovery.py`, `test_notation_predictor.py`, `test_frontiers.py`.
  - **Products End-to-End:** `EML-based Products/verify_all_products.py` → all 5 products verified.
  - **RunPod:** All pods (`bgvp95g1ydrgq3`, `u84lvt44rg70qm`) `EXITED` ($0 active GPU spend).

### 2. Newly Completed in Plays 0, 1, and 2 (Building on `exp21`)
1. **Play 0 (Housekeeping, v1.0.1 Release & 5 Products):**
   - Shipped `EML-based Products/` (5 verified standalone packages), minted Zenodo DOI `10.5281/zenodo.24827580`, refreshed `HANDOFF.md`, synced Radicle (`rad`), and redeployed live Atlas (`https://eml-atlas.exe.xyz`).
2. **Play 1 (100% Closure of `n=3, 4` Quantum Speedups + New `n=5, 6` `2.0x` Speedups):**
   - Closed **all 9 remaining** float-only `n=3, 4` classes (`(~x0)&(x1^x2)`, `(x0^x1)|x2`, `(x0==x1)&(x0!=x2)`, `(x0^x1)&x2`, `(~(x0^x1))&x2`, `x0^(x1&(x2^x3))` `2.0x`, `((x0^x1)&x2)^x3` `2.0x`, `x0|((x1^x2)&x3)` `1.333x`, and `NAE_4` `1.333x`) via exact Hadamard/CMatrix constructions in `eml/unnamed_quantum_discovery.py` (`1e-66` to `1e-63` in 256-bit Arb).
   - Added **5 new `n=5` and `n=6`** exact 256-bit Arb certified speedups (`n5: ((x0^x1)|(x2^x3))^x4`, `n5: (x0^x1)&(x2^x3)&x4`, `n6: (x0^x1)&(x2^x3)&(x4^x5)` **`2.0x`**, `n6: (x0^x1)|(x2^x3)|(x4^x5)` **`2.0x`**, `n6: ((x0^x1)&(x2^x3))|(x4^x5)` **`2.0x`**) + exported `exact_n6_2x_speedup.qasm` in `eml-quantum-circuits`.
   - Total exact zero-error quantum speedups certified in 256-bit Arb: **`23`** (`11/11` `n=3`, `6/6` `n=4`, `3` `n=5`, `3` `n=6`), reducing `C6_UNNAMED_QUANTUM_FLOAT` to **`0`**.
3. **Play 2 (`Sym_4 × Sym_4` 44-Mult Record, `3×3 @ 3×3` Laderman-Class + Live Icarus Verilog RTL Simulation):**
   - Discovered & 256-bit Arb certified **`Sym_4 × Sym_4`: `64 → 44` multiplications** (`-31.25%`, `div=1` exact integer via 2×2 Block-Strassen with `Sym_2 × Sym_2` & `Sym_2 × Mat_2` rank-6 blocks, Arb `1.36e-64` — beats Strassen `49` by 5 mults and beats target `<= 46` by 2 mults).
   - Certified **General `3×3 @ 3×3`: `27 → 23` multiplications** (`-14.81%`, `div=1` Laderman-class exact integer, Arb `1.86e-69`); flip-graph search targeting `< 23` did not find rank 22 within our budget (honestly recorded as open under `TRUST_BOUNDARY.md`).
   - Upgraded `generated_hw/tb_all_kernels.v` from a stub to a full cycle-accurate Verilog-2001 testbench instantiating all **11** RTL modules (`sym4_matmul_44mult.v` and `mat333_23mult.v` added) and verified live with **Icarus Verilog 13.0** (`RTL_VERIFY_OK modules=11 total_scalar_checks=1400`) alongside C99 parity (`C99_VERIFY_OK total_scalar_checks=140000`).

### 3. Remaining Open Plays for Future Sessions
- **Play 3 (Symbolic Radicals):** High-precision `mpmath.pslq` (80–200 digits) minimal-polynomial closure for `EML-5S`, `EML-6S`, and `EML-O6-9S` weights (matching `EML-4S` `CardanoCubic` closure), plus search for a 7–8 stage Order-6 or compact Order-8 scheme.
- **Play 4 (Formal Proof Frontier in Lean 4):** Extend `lean/EML/F16.lean` to recursive AST/DAG compiler soundness (`compile_f16_sound`), and extend `lean/EML/Khovanskii.lean` to explicit Pfaffian chain theorems matching the 6 systems in `eml/khovanskii.py` plus algebraic order-condition verification for `EML-4S`.

---

## Previous, 2026-12-04: Exp 21 Executed (All 5 Ranked Plays Complete) & Next Agent Roadmap

### 1. Immediate Workspace, Verification & Infra State (Start Here)
- **Git Working Tree (UNCOMMITTED on top of `d4b425a`):**
  - `HEAD` (`d4b425a`) sits 1 commit ahead of Radicle `rad/main` (`af67ebb`). All `exp21` code, Lean proofs (`EML.F16`, `EML.Khovanskii`), `9/9` Bet-2 kernels, RTL modules, tests, and doc updates sit **cleanly uncommitted** in the working tree for review.
  - Hygiene verified via `git status -s`: zero `.env`, compiled `generated_hw/verify_kernels` binaries, `experiments/exp13_runpod_outputs/`, or `registry.db` (275 MiB) changes present.
  - Modified/new files:
    - Python modules: `eml/bilinear_tensor_gpu.py`, `eml/hardware_codegen.py`, `eml/unnamed_quantum_discovery.py`, `eml/lie_trotter_discovery.py`, `eml/willow_105.py`, `eml/quantum_attention.py`, `eml/ledger.py`
    - Lean 4 proofs: `lean/EML/F16.lean` (new), `lean/EML/Khovanskii.lean` (new), `lean/EML.lean`
    - Generated RTL / C99 (`generated_hw/`): `fast_bilinear_kernels.h`, `verify_kernels.c`, `tb_all_kernels.v` (new), + **9** Verilog-2001 `.v` modules (`winograd_f33_5mult.v`, `sym3_matmul_18mult.v`, `cl30_21mult.v`, `dual_quat_24mult.v` added)
    - Experiments & JSON summaries: `experiments/exp21_next_plays.py` (new), `exp21_next_plays_summary.json` (new), plus refreshed `exp18_unnamed_quantum_summary.json`, `exp19_all_bets_summary.json`, `exp19_gpu_all_bets_summary.json`, `exp20_inspirations_summary.json`, `exp20_ledger_summary.json`
    - Tests & Docs: `tests/test_next_plays.py` (new), `tests/test_monogate_inspirations.py`, `README.md`, `ERRATA.md`, `HANDOFF.md`
- **Verified Local Checks (All Passing After Last Code/Test Edit):**
  - **Pipeline:** `.venv/bin/python -u experiments/exp21_next_plays.py` → exit `0` in `164.297s`
  - **Lean 4 (`lake v4.19.0` at `~/.elan/bin/lake`):** `cd lean && ~/.elan/bin/lake build` → `Build completed successfully` (**116 `.lean` files, `3,853` formal declarations = `3,837` theorems + `16` lemmas, `sorry=0`, custom axioms `=0`**, standard axioms `[propext, Classical.choice, Quot.sound]`).
  - **Python Test Suite:** `.venv/bin/pytest -q tests/test_next_plays.py tests/test_monogate_inspirations.py tests/test_all_four_bets.py tests/test_unnamed_quantum_discovery.py tests/test_atlas_server.py tests/test_discover_new_math.py tests/test_algo_discovery.py tests/test_notation_predictor.py tests/test_frontiers.py` → **`38 passed in 123.70s`** (0 failures, 0 skips).
- **External Infra (`Radicle` & `eml-atlas.exe.xyz`) — Stale vs Local `exp21`:**
  - **Radicle RID:** `rad:z4Mra8zTE9Yt5jdhz9M8hjpkGnypT` (remote `rad`, `rad/main` at `af67ebb`). Not yet pushed with `d4b425a` + `exp21`.
  - **Live Atlas (`https://eml-atlas.exe.xyz`):** Still serving the `exp20` deployment; needs redeploy (`scripts/deploy_exe.sh eml-atlas`) once committed/synced.
  - **RunPod:** All pods (`bgvp95g1ydrgq3`, `u84lvt44rg70qm`) were `EXITED` ($0 active GPU spend; verified from prior check). Local `.venv` has `torch 2.15.0+cpu`, `flint 0.9.0`, `mpmath 1.3.0`, `numpy`, and `gcc`; `stim`, `pymatching`, `scipy`, `iverilog`, and `verilator` are **not** installed locally.

---

### 2. Everything Completed in `exp21` (All 5 Ranked Plays) + Baseline `exp10`–`exp20`

1. **Play 1 (`Bet 2` 9/9 Bilinear Rank Records + C99/Verilog RTL):**
   - Solved & 256-bit Arb certified **9/9** structured bilinear targets (`unsolved=[]`) via `BTG.discover_structured_bilinear_suite(include_heavy=True, batch_base=192)` in `eml/bilinear_tensor_gpu.py`:
     - **`Sym_3 × Sym_3`**: `27 → 18` multiplications (`-33.33%`, `div=1` integer Z-flip-graph, Arb `3.37e-68` — beats Laderman `23`).
     - **`Cl(3,0)`**: `64 → 21` multiplications (`-67.19%`, `div=2`, `M_2(C)` Strassen-7 × Gauss-3, Arb `1.80e-65`).
     - **`Dual Quaternion`**: `64 → 24` multiplications (`-62.5%`, `div=2`, Karatsuba splitting, Arb `5.91e-67`).
     - **`Conv F(3,3)` (Toom-3)**: `9 → 5` multiplications (`-44.44%`, `div=6`, Arb `1.17e-67`).
     - Plus previously solved `Cl(2,0)` (`16→7`), `Sym_2` (`8→6`), `so(3)` (`6→5`), `Conv F(2,3)` (`6→4`), and `2×3 @ 3×2` (`12→11`).
   - Fixed integer-constant `O.mul` total-real `exp(exp(k))` overflow (`|k| >= 12`) using `_safe_int_mul` double-and-add (`ERRATA.md` `E-005`).
   - `HW.generate_and_verify_hardware_kernels()` generated `9` Verilog-2001 RTL modules + `generated_hw/tb_all_kernels.v` and passed **`C99_VERIFY_OK total_scalar_checks=90000`** under `gcc -O2 -std=c99`.
2. **Play 2 (`n=3, 4, 5` Exact Symbolic + 256-bit Arb Quantum Query Speedups `Q_E < D`):**
   - `UQD.certify_exact_n4_n5_arb_speedups()` + `discover_unnamed_quantum_algorithms` brought `C5_UNNAMED_QUANTUM_N3_ARB` to **7 Arb-256b certified speedups** (`exp18_unnamed_quantum_summary.json`):
     - `n4: (x0^x1)&(x2^x3)` (`Q_E=2 < D=4`, **`2.0x`**, Arb `1.61e-66`, `796` EML gates, `3` Willow CZs, depth `5`)
     - `n4: (x0^x1)|(x2^x3)` (`Q_E=2 < D=4`, **`2.0x`**, Arb `1.61e-66`, `812` EML gates, `3` Willow CZs, depth `5`)
     - `n5: ((x0^x1)&(x2^x3))^x4` (`Q_E=3 < D=5`, **`1.667x`**, Arb `8.97e-63`, `3,177` EML gates, `10` Willow CZs, depth `18`)
     - Plus `4` snapped `n=3` classes (`Q_E=2 < D=3`, `1.5x`).
3. **Play 3 (`EML-4S` Cardano Radical Closure, Order-6 `EML-O6-9S` & Willow `105q` TFIM):**
   - Closed `EML-4S` (`a0=19/110`) to exact `CardanoCubic` algebraic radicals via `eml/lie_trotter_discovery.py`.
   - `LTD.discover_order6_and_willow_benchmark` discovered & 256-bit Arb certified **`EML-O6-9S`** (9 symmetric Strang stages: Arb `2.33e-70`, degree-7 BCH norm `0.004766` = **`2.56x` better** than Yoshida-6 `0.012185`). (Note: weights are `~70`-digit `mpmath` Newton solutions rather than closed radicals yet.)
   - Fixed `W105.compile_gates_to_willow_105` serpentine grid mapping for `n_logical <= 105` and benchmarked 10q 2D (`2×5`) TFIM + `105q` Willow `{PhasedXZ, CZ}` compilation (`swaps=0`; `EML-4S`: `832` CZ / `1.013e-03` err vs Suzuki-4: `1040` CZ / `1.183e-03` vs Omelyan PEFRL: `832` CZ / `1.093e-03`; `EML-5S`: `1040` CZ / `2.486e-04`).
4. **Play 4 (`105q` Surface-Code Depolarizing MC & `64q` E2E QSVT Attention):**
   - `W105.run_surface_code_depolarizing_mc` (`3,000` shots/distance across `d=3 (17q)`, `d=5 (49q)`, `d=7 (105q)` with exact rotated-grid BFS Z-DEM MWPM, `ERRATA.md` `E-005`): at `p=0.001`, staggered `Λ(3→5) = 7.0x` vs naive `1.35x` (`d=7 p_L = 0.0` staggered vs `0.001333` naive); at `p=0.002`, staggered `Λ(3→5) = 4.25x, Λ(5→7) = 2.40x` vs naive `1.06x`.
   - `QAT.benchmark_e2e_qsvt_attention_willow` stitched 64-qubit 4-token E2E QSVT Attention (Schmidt state-prep + Bell Kernel `1.22e-15` + 6-layer SU(2) QSP `L_inf = 0.01588`) onto Willow `7×15` (`199` native CZs, `750` PhasedXZ, depth `46`, **`CosSim = 0.998966`**).
5. **Play 5 (Lean 4 Formal Moat + Ledger & Governance Sync):**
   - Formalized [`lean/EML/F16.lean`](lean/EML/F16.lean) and [`lean/EML/Khovanskii.lean`](lean/EML/Khovanskii.lean) (`sorry=0`, zero custom axioms) bringing the Lean corpus to **`3,853` declarations across `116` modules**. Refreshed `eml/ledger.py`, `exp20_ledger_summary.json` (12 claims strictly typed under `TRUST_BOUNDARY.md`), `README.md`, and `ERRATA.md`.
6. **Prior Baseline (`exp10`–`exp20` Already on `af67ebb`):**
   - `exp13` Atlas (`44,274,906` EML trees evaluated, `7,961` Arb-256b + `5,476` mod `2πi` identities); `exp15` Clifford/Dirac/Shor `N=15`; `exp16` oracle + QAOA PSLQ discovery; `exp17` 25 ODE/PSLQ/Lie/Bilinear theorems; `exp19` Bet 1–4 originals (`EML-4S/5S/6S`, Bell SWAP kernel `-87.5%` CNOTs, QSVT `P_6 <= 0.9862` `CosSim=0.999934`); `exp20` Khovanskii `6/6` domain certificates & `F16` DAG compression (`-79.2%`).

---

### 3. Ranked Next Plays for the Next Agent

#### Play 0 (Immediate Housekeeping — 15 min): Commit, Sync `exp18`/`C6`, Surface `exp21` in Atlas UI, Redeploy & Push Radicle
1. **Fix minor `C6` double-count in `exp18_unnamed_quantum_summary.json` / `exp21_next_plays.py`:** `higher_bit_arb_certified` proved `n4: (x0^x1)&(x2^x3)` and `n4: (x0^x1)|(x2^x3)`, while their matching records inside `n4_discovered` still have `arb_256b_certified: false`, so `eml/ledger.py` counts `13` in `C6_UNNAMED_QUANTUM_FLOAT` instead of `11` unique uncertified `n=3, 4` classes (`7` at `n=3`, `4` remaining at `n=4`). Sync `arb_256b_certified=true` back into `n4_discovered` for those two classes and refresh `exp20_ledger_summary.json`.
2. **Update Atlas UI (`dashboard/atlas.html`, `eml/atlas_server.py`):** Wire `exp21_next_plays_summary.json` and `higher_bit_arb_certified` into `load_atlas_data()`, `renderUnnamedQuantum()`, and `renderFourBets()` so the live web UI renders `n=4/5` speedups, `9/9` Bet-2 records, `EML-O6-9S`, QEC MC `Λ`, and 64q E2E QSVT Attention (`test_atlas_server.py` covers server regression).
3. **Commit, Radicle sync & redeploy:** Commit cleanly (do **not** stage `.env`, `verify_kernels`, raw RunPod logs, scratch files, or `registry.db`), re-run `pytest`, then push `git push rad main && rad sync --announce` and `scripts/deploy_exe.sh eml-atlas`.

#### Play 1 (Highest Quantum-Algorithm ROI): Close Remaining `11` Float `Q_E < D` Predicates + Systematic `n=5, 6` Search
- **Remaining uncertified classes (`exp18_unnamed_quantum_summary.json`):** `7` at `n=3` (incl. `MAJ_3` and `NAE_3`) plus `4` remaining at `n=4` (`x0 ^ x1*x2 ^ x1*x3`, `x0*x2 ^ x1*x2 ^ x3`, `x0 ^ x1*x3 ^ x0*x1*x3 ^ x2*x3 ^ x0*x2*x3`, and `NAE_4`).
- **Why they failed Givens snapping:** Unused ancilla subspaces (`dim - n >= 2`) rotate arbitrarily under continuous L-BFGS, turning canonical Hadamard gates into irrationally rotated Givens columns.
- **Concrete Execution:** Bypass generic Givens decomposition on those 11 classes by extracting exact small Hadamard/rational unitary templates (`verify_exact_cmatrix_quantum_query` pattern already succeeded on `n4`/`n5` in `eml/unnamed_quantum_discovery.py`!), certify in 256-bit Arb, compile to Willow `{PhasedXZ, CZ}`, and promote all `11` from `C6` to `C5`. Then extend permutation-canonical enumeration + GPU search to `n=5, 6` symmetric/structured predicates.

#### Play 2 (Algebras & Hardware Verification): General `3×3` MatMul `< 23` / `Sym_4` + Cycle-Accurate Verilog Simulation
- **Concrete Targets:**
  1. Push the C/CUDA `flip_graph_z_search` engine in `eml/bilinear_tensor_gpu.py` from `Sym_3` (`18`) to full **general `3×3 @ 3×3` matrix multiply (`< 23` over $\mathbb{Z}/\mathbb{Q}$, beating Laderman)** and **`Sym_4 × Sym_4` (`<= 46`)**, plus export all new kernels to `eml/hardware_codegen.py`.
  2. Install **`iverilog` + `verilator`** (`pacman -S iverilog verilator`) and execute [generated_hw/tb_all_kernels.v](generated_hw/tb_all_kernels.v) so all `9` Verilog-2001 modules have live RTL simulation verification alongside C99 parity (`90,000` checks).

#### Play 3 (Symbolic Analysis & Full QEC Realism): Minimal-Polynomial Closure for `EML-5S`/`EML-O6-9S` + `stim`/`pymatching` Full `X+Z` QEC
- **Symbolic Radicals:** Run high-precision `mpmath.pslq` / integer-relation search (80–200 digits) on `EML-5S`, `EML-6S`, and `EML-O6-9S` weights in `eml/lie_trotter_discovery.py` to replace `O.const(Fraction(...))` float-seeded approximations with exact symbolic `O.Expr` radicals (matching `EML-4S` `CardanoCubic` closure), and search for a 7–8 stage Order-6 splitting or compact Order-8 scheme.
- **Real `stim` QEC Benchmark:** Install `stim` and `pymatching` in `.venv` and add a side-by-side full multi-round `X+Z` phenomenological/circuit noise Stim verification harness in `eml/willow_105.py` alongside the built-in vectorized MC.

#### Play 4 (Formal Proof Frontier): AST-Level `F16` Soundness & End-to-End Khovanskii Pfaffian Chains in Lean 4
- **Next Lean Targets (`lean/EML/`):**
  1. Extend `lean/EML/F16.lean` from pointwise real equalities (`f0_eml_eq_eml`, etc.) to recursive AST/DAG compiler soundness over `EML.Tree` (`compile_f16_sound`).
  2. Extend `lean/EML/Khovanskii.lean` from `rolle_iterated_zero_bound` and `exp_linear_at_most_one_zero` to explicit Pfaffian chain theorems matching the 6 systems in `eml/khovanskii.py` (`tanh`, `coth`, QHO `n=0..2`) plus algebraic order-condition verification for `EML-4S`.

---

### 4. Pitfalls & Hygiene Rules for the Next Agent
- **Keep `TRUST_BOUNDARY.md` sacred:** Never relabel `OPTIMIZED_EMPIRICAL_FLOAT` or `BOUNDED_FINITE_CHECK` as `CERTIFIED_ARB_256B` or `PROVED_LEAN4`. Log numerical/mathematical bug fixes cleanly in `ERRATA.md`.
- **Total-Real `O.mul` Overflow Hazard (`E-005`):** Avoid `O.mul(O.const(k), expr)` inside total-real EML verification for `|k| >= 12` (`exp(exp(k))` overflows float/exp bounds); use `_safe_int_mul` double-and-add trees instead.
- **Git & Large Files:** Do **not** commit `.env`, `generated_hw/verify_kernels`, `experiments/exp13_runpod_outputs/`, or scratch files; avoid dirtying `registry.db` (275 MiB).
- **Radicle Workflow:** Push changes to `rad` (`git push rad main && rad sync --announce`). If `radicle-node` is stopped or keystore-locked, ask the user once to run `eval "$(ssh-agent -s)" && rad auth && rad node start` since [keys/radicle](file:///home/sachmeet/.radicle/keys/radicle) is passphrase-protected.

---

## Historical Handoffs



## Latest, 2026-11-25: Exp 9 at scale on a RunPod GPU

The user asked for the ranker inside the decoder search, bigger decoders,
larger trees for more training data, and the GPU work on RunPod (the RunPod
MCP plugin is signed in via `/mcp`). Commits `de1881c` (code) and `188af3e`
(results; README paragraph "At scale, on a GPU" in the Exp 9 results).

- **Code**: `eml/decoder.py` now has `TDecoder` (pre-norm causal
  transformer, target embedding at every position) beside the GRU,
  `generate_many`, held-out loss, `keep_best` early stopping, bf16 on CUDA.
  `eml/rankers.py` gained `tree_vectors` and device-safe index caching.
  `experiments/exp9_scale.py` is the driver (decoder → candidates →
  tree-encoder rerank, score = ranker + α·logp, `ranker_all` baseline, one
  self-improvement round). `scripts/runpod_exp9.sh push|run|tail|pull`.
  Tests: `tests/test_exp9.py` (6 pass).
- **Result**: data was the limit. A 5M transformer overfits 571k trees ≤ 8;
  on 3.58M trees ≤ 9 the 26M transformer (d 512 × 8) is still improving
  (held-out 0.084). On size-10 targets, decoder + rerank (α = 0) solves 22%
  within 10 and 58% within 100 candidates, against 14% / 45% for the ranker
  scanning all 40.2M trees (median 60 vs 132). α tuned on training sizes is
  too high for larger targets; use α = 0. Numbers: `experiments/exp9_scale_g*_summary.json`.
- **Pod**: `u84lvt44rg70qm` ("eml9-sweep", RTX 4090, EUR-IS-2, $0.89/h) is
  **stopped, not terminated**. Its 30 GB `/workspace` keeps the checkpoints
  (`/workspace/eml9/corpus`: `scale_ranker_u8_d128.pt`,
  `scale_g10_t512x8_decoder_round*.pt`) and bills at the stopped-disk rate.
  Spent $2.92. Account SSH keys do not match local ones: create pods with env
  `PUBLIC_KEY` = `~/.ssh/id_ed25519_runpod.pub`; `ssh.direct` changes on every
  start. Only touch RunPod resources this project created.
- **Next GPU steps**: larger decoder trained on all minimal trees ≤ 10
  (18.75M classes at size 10); ranker retrained on ≤ 9 (needs a sampled
  softmax, full softmax over every tree does not scale); then targets beyond
  enumeration (the open gaps: `−x`, `sinh`, `cosh`, `i`, `π`). A
  diffusion-style generator was discussed as a later comparison arm, not built.
- **Exp 8 N = 7 `{1,x,y}`** is still running locally (pid 2036091, started
  2026-11-25 ~13:30 IST, detached with `setsid nohup`). Filters done
  (75,955 of 92,367 candidates survive); sizes 3–6 selected (3/16/27/127
  rules); size-7 rule selection has printed nothing since 15:02 on
  2026-11-25. Log `experiments/exp8_laws_n7_xy_output.log` (uncommitted
  until done). When it ends: add `import EML.Laws7` to `lean/EML.lean`, full
  `lake build` (no `sorry`), pytest, compare with n = 6, update README Exp 8,
  DISCOVERIES, FUTURE, this file; commit. If size 7 never finishes, the
  Python e-graph is the bottleneck (open thread 3).
- `sweep.log` at the repo root is a stray from a local test of the run
  wrapper; not part of the results, safe to delete.

## Latest, 2026-11-24 (afternoon): Exp 9, Lean programs, "for all", N = 7

The user asked for, in this order: the Exp 9 corpus, the ranker comparison,
the small decoder, then the Lean semantics of apply programs, Exp 8 at N = 7,
and "find for-all in the tree". The user offered RunPod for GPU work; it is
not needed yet. The CPU is enough for the current models; RunPod is the plan
for a transformer decoder at scale.

- **Corpus**: `eml/corpus.py` (`AllTrees`: every tree over `{1, x}` with
  values; four-token strings), `experiments/exp9_corpus.py` writes
  `corpus/` (git-ignored, regenerable, 154 s).
- **Rankers**: `eml/rankers.py`, `experiments/exp9_rankers.py` (41 min).
  On unseen size-7/8 functions, the tree encoder's median is 34 candidates
  against 175,718 for cost order; ID embeddings get 431,502. Results are in
  README `#exp9-results`.
- **Decoder**: `eml/decoder.py` (a GRU with constrained best-first search
  over many targets at once), `experiments/exp9_decoder.py` (rounds of
  pool search → verified trees → retrain; 61 min). Test, solved within
  10,000: round 0 92% at size 7 / 15% at size 8; round 2 90% / 74%. Torch is the CPU build, installed
  with `uv pip install --python .venv/bin/python torch --index-url
  https://download.pytorch.org/whl/cpu`.
- **Lean programs**: `lean/EML/Programs.lean` (`eval_flat`, `binPow_eq`,
  `lagarias_program`, `rh_program_iff`). **Lean "for all"**:
  `lean/EML/ForAll.lean` (`pi1_iff_identity`), plus
  `experiments/forall_identity.py`.
- **Exp 8 N = 7** (`{1,x,y}`): running in the background; output
  `experiments/exp8_laws_n7_xy_output.log`, and `lean/EML/Laws7.lean` when
  done (not yet imported in `EML.lean`). The `flagged` filter makes judging
  slow at n = 7 (FUTURE.md: memoize mpmath values).

## Current work, 2026-11-24

Repo local-only on `main`. Commits since the 2026-11-19 notes below:
`4a7e3d6` (Circuit + Arb, Ramanujan), `980de72` (transformer on Circuit + Arb),
`bd4a3fd` (explorer transformer tab), `7b848dc` (certified reversible oracle,
`eml.dual`, `eml.lie`), `3bd8831` (SU(n) compiled into gates), `5b58e38`
(symmetries, from a subagent, verified independently), and the commit that
carries this file (flagged-probe fix, both n = 6 law reruns, docs).

**Standing rule from the user:** use the fast evaluator (`eml.circuit` + Arb
via python-flint, `pip install -e '.[ball]'`) for all new work. flint rounds at
the global `ctx.prec`: set it around every arithmetic block.

What exists now (details and tables in README sections `#circuits`, `#lie`,
`#lie-compile`, `#symmetry`, `#flagged-probes`, `#quantum`, `#transformer`,
`#experiment-9`):
- `eml/circuit.py`: hash-consed DAG, mpmath and Arb evaluation, cut-safety.
- `eml/transformer.py`: `Compiled` (compile once, Arb with adaptive
  precision, constants audited against `exact_eval`).
- `eml/dual.py`, `eml/lie.py`, `eml/lie_compile.py`: AD on circuits; SU(n)
  one-parameter subgroups, generators, brackets, structure constants; whole
  group elements compiled with four measured reductions.
- `quantum/eml_reversible.py`: bit-sliced simulation, workspace reuse levels,
  certified ulp errors (exhaustive at 10 bits).
- `eml/symmetry.py`, `lean/EML/Symmetry.lean` (17 theorems).
- `eml/laws.py`: sixth filter `flagged`; four false `{1,x,i}` rules removed by
  rerunning both n = 6 selections.
- `docs/ramanujan_explorer.html`: two-tab explorer (Ramanujan, transformer),
  also published as a private claude.ai artifact.

- `eml/operators.py`, `lean/EML/Operators.lean`, `experiments/quantum_operators.py`:
  the non-commutative layer (apply, d/dx, X), Weyl algebra, oscillator to
  n = 7, qubits as substitutions, CHSH 2√2 (user asked for this after the
  quaternion and matrix findings: EML alone cannot multiply non-commuting
  things). The explorer's transformer tab now has self-attention
  (`experiments/transformer_explorer_export.py`).

- `eml/apply.py`, `experiments/apply_compression.py` (10 s): apply as a program
  operator (step map + log n apply nodes) on Ramanujan, Lagarias/RH, Γ and
  Simpson; description vs executed sizes (README `#apply`).

Where the user is heading now: an "LLM of math" over about four tokens
(`E 1 x y` in prefix order). The plan is in README `#experiment-9` and the
first open item in FUTURE.md (corpus exporter, tokenizer study, one small
decoder, comparison with the heuristic, verify-and-train loop).

Regression on 2026-11-24 with the `flagged` filter: 301 passed, 16 skipped,
19 subtests passed in 4 min (`pytest -q --ignore=tests/test_gpu_search.py
--ignore=tests/test_substrate.py`). The full `lake build` (6,716 jobs,
including `EML.Operators`) passes with no `sorry`. The `{1,x,i}` rerun was
stopped during schema selection (README `#flagged-probes`); its committed
rules file is still the earlier run's.

## Earlier work, 2026-11-19

The user requested a project overview and continuation, then explicitly chose
all three active threads with parallel subagents: transformer arithmetic,
reversible quantum EML, and identity discovery. The repository is local-only on
`main`; the latest commit is `c18c9f6`. Preserve the existing uncommitted work.
Do not commit unless the user asks.

The top of `README.md` now maps the project layers. The historical experiment
spec is still `CLAUDE.md`; later user-directed circuit work extends its original
scope. Compiling transformer arithmetic is distinct from training an Exp 9
discovery model. Numerical tests, search bounds, and Lean theorems retain their
separate evidence grades.

The current changes and reproducible checks are described in the README sections
for transformer circuits, reversible circuits, and analytic sectors. The earlier
notes below preserve the search commands and longer-term open threads; their
commit references describe an older snapshot.

Completed in this continuation:

- `eml/transformer.py` defaults to total real arithmetic. `EML.Transformer`
  proves its primitive contracts and all-real GELU, with seven Python `rfl`
  bindings in the driver. The block has 10,613 gates versus 1,967 in compact
  mode; its five-trial error is 3.3e-16 against float64. A separate 44-input
  zero block passes. Whole-block proof and fixed-point execution remain open.
- `quantum/eml_reversible.py` has validated input encoding, corrected signed
  comparisons/range reduction, and compute/copy/uncompute tests. The driver
  compares four/eight guard bits at three widths. Workspace is unoptimized;
  sampled accuracy and exact reversible simulation remain separate results.
- `eml/sectors.py` handles the log-lift schema. Its sine example has corrected
  guards `x ≠ 0` and `sin 1 − π ≤ Arg x < π`, with a Python-bound Lean proof.
  General solver completeness is not a Lean theorem.

Reproduce with `.venv/bin/python experiments/transformer_circuits.py`,
`experiments/quantum_eml_gate.py`, and `experiments/exp8_sector_domains.py --lean`.
The transformer experiment takes about eight minutes for all fifteen rows.
Full `lake build` passes, including the new `EML.Sectors` import. The HTTP test
needs localhost socket access and passed when rerun outside the sandbox.
Final Python regression: 249 passed, 16 skipped, 19 subtests passed, excluding
the two PyTorch-dependent files and the HTTP test. The HTTP test separately
passed, for 250 passing tests across these runs. Both new Python-to-Lean binding
drivers were rerun successfully. No `sorry` or added axioms occur in `lean/EML`.

## Earlier search handoff

Repo: `/home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML`, branch `main`,
at `2e19fff` plus this file. No git remote: the repo is local only. Owner: the user
(project lead, Kartar AI Labs).

## Read these first (do not re-derive them)
- `DISCOVERIES.md` — everything found and invented, with grades, plus the
  **gap analysis for predicting new math** (section D). Start here.
- `CLAUDE.md` — the Exp 8 spec (gates, components, validation checks,
  working agreement rules 11–14: Lean is the arbiter, budgets stated, no
  novelty claim without a literature check, count the gap).
- `README.md` — Exp 8 sections (v2 engine, `{1,x,i}`, vocabulary, Fungrim,
  families, RH) with all tables; `FUTURE.md` — open items, newest at the top
  of "Surfaced during Experiment 8".
- Commits: `4b08dd7` (fast engine), `9aaa923` (unwinding guards, boundary
  search, schemas), `727801a` (i token, vocab, Fungrim, families, RH),
  `2e19fff` (DISCOVERIES.md).
- `lean/EML/RH.lean` — the RH statement (`RH_EML`, `LagariasCriterion`),
  with an exact list of what is and is not proved.

## Environment
- Python: `.venv/bin/python`. Tests: `.venv/bin/python -m pytest -q
  --ignore=tests/test_gpu_search.py --ignore=tests/test_substrate.py`
  (torch absent; full suite ~20 min, 207 pass). `EML_LEAN_TESTS=1` enables
  the Lean tests in `tests/test_laws.py`.
- Lean: `~/.elan/bin/lake build` in `lean/` (≈ 6,700 jobs now that
  `FamilyLaws` imports all of Mathlib; give it > 50 min; it is incremental,
  so re-run if a timeout cuts it). `lake env lean EML/X.lean` checks a file.
- 16 cores, 62 GB RAM. No sympy in the venv (a small normaliser is in
  `eml/vocab.py`). Fungrim was cloned (commit b7c3ca6e) to a session
  scratch dir that will be gone: re-clone
  `https://github.com/fredrik-johansson/fungrim` into a fresh directory and
  pass `--fungrim <path>`; it is parsed with `ast`, never executed.
- Gotcha: never `pkill -f <pattern>` (or `pgrep … | xargs kill`) in a shell
  command whose own text contains the pattern elsewhere — it kills the shell
  (exit 144). Kill in a separate command.
- Gotcha: Mathlib's `ring` falls back to `ring_nf` and "succeeds" with goals
  open, so inside `first | …` cascades use `ring1`.
- Gotcha: Gödel numbers of trees with macro leaves are doubly exponential in
  size; never compute them in bulk (mining sorts macro trees by bytes).

## How to reproduce the main results
| result | command | time |
|---|---|---|
| `{1,x,y}` laws n ≤ 6 + Lean | `experiments/exp8_laws.py --n 6 --leaves 1,x,y --lean --lean-out lean/EML/Laws.lean --rules-out laws/rules_n6_xy.json --out experiments/exp8_laws_n6_xy_summary.json` | ~35 min |
| `{1,x,i}` laws | same with `--leaves 1,x,i --prefix lawi --lean-out lean/EML/LawsI.lean` and `_xi` outputs | ~5 h |
| Ramanujan π circuits | `experiments/ramanujan_pi.py` | not timed |
| Circuit benchmark | `experiments/circuit_benchmark.py` | not timed |
| transformer circuits (Arb) | `experiments/transformer_circuits.py` | 48 s |
| reversible oracle sweep | `experiments/quantum_eml_gate.py` | 62 s |
| AD + Lie groups | `experiments/lie_dual.py` | not timed |
| SU(n) compiled, ablation | `experiments/lie_compile.py` | not timed |
| symmetries | `experiments/exp8_symmetry.py` | not timed |
| quantum operators | `experiments/quantum_operators.py` | ~2 min (n = 7 oscillator: 100 s) |
| apply programs | `experiments/apply_compression.py` | 10 s |
| Gate 1 | `experiments/exp8_gate1_known_laws.py --lean` | ~20 min |
| vocabulary | `experiments/exp8_vocabulary.py` | 1 min |
| Fungrim | `experiments/exp8_crossref.py --fungrim <clone>` | 1 min |
| fixed-point constants | `experiments/exp8_fixed_constants.py` | 9 min |
| family laws + Lean | `experiments/exp8_family_laws.py` | ~5 min |
| RH in EML | `experiments/exp8_rh_eml.py` | 1 min |

Determinism: the `{1,x,y}` rerun reproduced its rules SHA exactly; the
current `{1,x,y}` SHA is in `experiments/exp8_laws_n6_xy_summary.json`.

## Where the user is heading
The user drives toward "predicting new math" with EML as tokenizer and,
later, a transformer. Their ideas this session, all now implemented in
some form: repeated subtrees as tokens (DAG/macros), a token for `i`,
cross-referencing a math dictionary, `=`-style queries, operators built from
trees, indexing over tokens to reach Σ/RH. They asked "how are you sure
EML cannot reach fix/iter/sum" — answered in README ("Families" section):
finite versions are trees; variable/infinite ones are provably outside
(differential algebraicity; Lambert W non-elementary); single constants
like Ω are open.

## Open threads, in suggested order (details in DISCOVERIES.md §D, FUTURE.md)
1. **Exact domain solver**: derive sector conditions from the unwinding
   normal form; replace probe strata as Lean guards (verify against the
   `sin 1 − π ≤ Arg x < π`, `x ≠ 0` example, now handled by the schema-specific sector solver).
2. **Single-operator search**: enumerate small 2-hole fragments, test
   completeness (exp, Log, x−y reachable), rank by library cost. Check the
   paper for variants it already lists first (rule 13).
3. **Exp 9 held-out prediction**: proposer trained on n ≤ 6, scored on
   enumerable n = 7 (needs N = 7 laws; Python e-graph is the bottleneck —
   egglog or a compiled core).
4. **RH bridge**: prove `LagariasCriterion ↔ RH_EML` modulo Lagarias's
   theorem; first switch to gadgets without excluded points (0, `e^e`).
5. Family laws: larger budgets, free variable x, the 3 unproved laws, the
   22 zero-intermediate compilation failures.
6. New operators: `fix` started — rational trees (`eml/rational.py`,
   `experiments/exp8_rational_trees.py`, ~75 min at n = 9 with
   `--cache <scratch dir>`; `lean/EML/Rational.lean`). Ω, ln 2, 1/2 are
   Lean-proved fixed points of 9/6/9-node trees; φ and √2 of 19-node
   root-finder trees (`eml/rootfind.py`, `experiments/exp8_root_fix.py`;
   the library-10 rerun needs ~20 GB free). See FUTURE.md for next steps. Still open: `d/dx` on trees, and the finite Ω bound (MITM 21–23).
7. Operator ladder (`lean/EML/Ladder*.lean`, `eml/ladder.py`,
   `experiments/ladder_operators.py`, ~35 s with Lean bindings): + and −
   total on ℝ, powers/roots/logs, trig on ℂ, inverse trig, floor/fract from
   the branch cut, Γ and m! as certified limits, DFT₂ and the Gaussian Fourier
   pair. Next: zero-safe (lifted) multiplication so the upper rungs lose
   their excluded points; floor-based integer `n!` (Mazzanti terms) as one
   tree; DFT for N = 3 (needs `Env` beyond `Fin 3` for larger N); minimal
   sizes per operator by search.
8. Dictionary circuits (`eml/dictionary.py`, `experiments/dictionary_circuits.py`,
   `experiments/dictionary_minimal.py`; Fungrim clone via `--fungrim`): 678
   entries compile, one shared circuit of 5,014 gates. Next: feed exhaustive
   minima back as gadgets, more than 3 variables, `Re`/`Im` for real
   variables, Lean certificates for the smallest circuits.
Commit only when the user asks; commit messages end with the
`Co-Authored-By` line from the current system reminder.

## Suggested skills
- `tdd` — new modules here were built test-first or with regression tests
  (`tests/test_laws.py`, `tests/test_family.py`); keep that discipline.
- `diagnose` — for soundness bugs (every serious result so far depended on
  catching one: branch sign, near-zero impostors, cut bands).
- `code-review` — before committing large engine changes (`eml/ruler.py`,
  `eml/laws.py` filter chain).
- `simplify` — the family/crossref/vocab modules grew quickly.
- `artifact-design` (via the Artifact tool's quickstart) — if the user wants
  `DISCOVERIES.md` shared as a page.
