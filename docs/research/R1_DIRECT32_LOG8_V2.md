# Direct32 Log8 v2 · two columns per clock

**V2 reduced two-decision system clocks by 58.40% and ATG clocks by 54.67% at unchanged Log8 traffic.** Use v2 for the next local timing study. Keep the [v1 Log8](R1_DIRECT32_LOG8.md) and [14-bit](R1_DIRECT32.md) controls. The two-decision fixture tests integer equivalence on prompt 151646. It cannot measure model quality, routed frequency, board throughput or speculative acceptance.

[Machine-readable results](R1_DIRECT32_LOG8_V2.json) include the full opcode and executor-state counts, layer and logit hashes, per-port counters, wave measurements and primitive inventories.

## F1 · both halves of each HBM word

The [bank](../../hardware/qwen_hbm/hbm_bank.sv) already stores adjacent activations in a 68-bit word. With `R1_LOG8_K2`, one FIFO pop reads that pair, registers both 256-bit weight halves and advances the column by two. The last pair starts at depth minus two. Two header pops still supply 32 signed Q18 row peaks. There is no change to v1's sparse offsets, packing, activation tags, tail masks or row order.

The [pair core](../../hardware/r1_f2/log8/core.sv) runs two instances of the original 32-lane core. Both see the same peak and first/last enables. Each accumulates alternate terms through the original [Log8 PE](../../hardware/r1_local/pe.sv). Addition modulo 2³² is associative, so adding the partial dots before the sole scale and rounding step preserves every bit. Even the maximum absolute sum of 8,960 Q14 products is only 146,800,640. The 16 banks now issue up to 1,024 products per clock. DMA fill, missing responses and ordered drain still cost clocks.

The [wave bench](../../hardware/r1_parallel/waves.cpp) sums start-to-done clocks across waves, excluding cold activation preload. The stalled case adds 32 clocks of response latency and independent address, data and output stalls. Each beat below is **256 bits**. Each paired payload uses two beats. The [C++ Q14 checker](../../hardware/r1_f2/log8/verify.py) matched all 24,064 checkpoint outputs, including the integer row drain. The binary digest equals v1.

| Depth × rows | v1 clocks | v2 clocks | v1 stalled | v2 stalled | Beats per run |
|---|---:|---:|---:|---:|---:|
| 1536 × 1536 | 6,648 | 4,368 | 7,905 | 6,326 | 73,920 |
| 1536 × 8960 | 39,632 | 25,952 | 47,014 | 37,529 | 431,200 |
| 8960 × 1536 | 30,078 | 16,674 | 31,770 | 22,421 | 430,272 |

## F2 · measured system profile

| System clocks | v1 | v2 | Saved |
|---|---:|---:|---:|
| Bank states | 8,403,296 | 5,328,592 | 3,074,704 |
| Activation preload | 1,024,474 | 522,210 | 502,264 |
| RMSNorm including final | 10,694,007 | 539,828 | 10,154,179 |
| RoPE | 4,528,851 | 315,224 | 4,213,627 |
| SwiGLU | 2,509,696 | 2,509,920 | -224 |
| Other | 3,565,396 | 3,565,405 | -9 |
| **Total** | **30,725,720** | **12,781,179** | **17,944,541** |

These are disjoint counts from [sim.cpp](../../hardware/r1_system/sim.cpp). Bank time includes START_BANK and RUN_BANK (states 18 and 19), and preload is state 14. The other named rows use nonprojection opcodes. The remainder includes bias, residuals, attention, maximum, memory waits and control. The [earlier short-executor profile](R1_PROFILE.md) predates v1's streamed activation encoding and eight-element SwiGLU batches. The v1 log puts 22,322,424 clocks (72.65%) outside the bank states.

The new [vector unit](../../hardware/r1_f2/log8/vector.sv) caches 1,536 signed Q18 logs with their signs. Its input LOG and output EXP pipelines overlap, with separate counters for accepted ROM words, returned logs and completed products. The [executor](../../hardware/r1_exec/r1_exec.sv) keeps the existing scratch latency and holds each constant address through stalls.

* **RMSNorm** scans once for the maximum doubled log, including epsilon in the bound. It replays cached logs through EXP at the original dynamic precision, summing rounded epsilon first and then one rounded square per clock. The gain stays in Q18 through addition to the input and gamma logs. The final EXP still rounds to Q32.32 before activation encoding. Moving gain across that rounding boundary could change the subsequent codes.
* **RoPE** streams alternating cosine and sine coefficients. The sine term reads the cached partner at index XOR 64 and flips sign in the lower half. Both products round separately before the checked signed add. The ROM order preserves the ATG line access pattern.
* **SwiGLU → DOWN** sends each rounded SwiGLU result through the executor LOG pipeline during single-row decode. The banks receive all 8,960 logs before DOWN starts and apply peak-relative coding on issue. Larger batches retain scratch preload. GATE and UP still execute sequentially, and the existing eight-element SwiGLU pipeline still writes scratch.

RMSNorm and RoPE together account for 14,367,806 saved clocks. Fusion removes 56 × 8,969 preload clocks and adds four drain clocks per SwiGLU invocation, a net saving of 502,040 clocks across those two buckets. The largest remaining nonbank opcode is SwiGLU. The nine extra clocks in other work reflect changes in the timing of handshakes.

| Two decisions | Direct32 | Log8 v1 | Log8 v2 | v1 / v2 |
|---|---:|---:|---:|---:|
| System clocks | 30,710,089 | 30,725,720 | 12,781,179 | 2.404× |
| ATG clocks | 32,280,561 | 32,296,041 | 14,639,573 | 2.206× |
| Physical weight beats | 169,027,168 | 96,672,352 | 96,672,352 | 1× |

The wide behavioral XPM system trace matched v1 byte for byte and matched the independent integer reference for all 56 layer hashes and both full 151,936-logit hashes. Both benches selected **692 then 151649** and reached 32 simultaneous readers. System KV traffic was 7,168 writes and 10,752 reads. ATG checked tokens and traffic, including 237,651 constant lines and 3,584 KV stores. It rejected ROM and weight errors at clocks 11 and 13,638. The hash checks belong to the system bench.

## F3 · sharing the weight stream

The [single-bank bench](../../hardware/r1_f2/log8/batch.cpp) compares one and four independent contexts on identical deterministic weights. One DMA pair, FIFO and header decoder feed four activation memories, peak trackers, pair cores and drains. The sink accepts four 64-bit outputs together. Each context has its own signs, codes and log peak. The C++ kernel checks each dot at a power-of-two scale. The stalled run reuses the loaded activations and applies AR, R and output stalls.

| Depth | Payload issue clocks | Physical beats | B=1 and B=4 clocks | Both stalled | Dots B=1 → B=4 |
|---|---:|---:|---:|---:|---:|
| 1536 | 768 | 1,540 | 976 | 1,276 | 32 → 128 |
| 8960 | 4,480 | 8,964 | 5,078 | 6,641 | 32 → 128 |

The measured 4× dots per clock at 1× weight traffic assumes parallel activation inputs and four-wide retirement. A full speculative decoder would also need a proposal source, verification and KV commit logic, and a system-wide path for four outputs. The autonomous replay uses B=1. The [B=2 follow-up](R1_DIRECT32_LOG8_V2_B2.md) parameterizes the bank and wires two complete contexts through one weight stream.

## UltraScale+ resources

| Mapped top | LUT | FF | SRL16E | URAM288 | DSP |
|---|---:|---:|---:|---:|---:|
| Direct32 bank | 33,815 | 9,433 | 3,106 | 10 | 0 |
| Log8 v1 bank | 8,924 | 4,535 | 49 | 10 | 0 |
| Log8 v2 bank | 15,411 | 5,814 | 49 | 10 | 0 |
| Log8 v2 B=4 bank | 59,146 | 12,570 | 196 | 16 | 0 |
| Shared RMSNorm / RoPE unit | 1,145 | 573 | 21 | 0 | 0 |

Sixteen B=4 banks would use 946,336 LUTs (72.59%), 201,120 FFs (7.71%) and 256 URAMs (26.67%) against the [VU47P device totals](r1_vivado/util.rpt) of 1,303,680, 2,607,360 and 960. This multiplication excludes LUTs used as shift registers or distributed RAM, the rest of the datapath, scratch, interconnect, shell reservations and routing. It is a capacity screen only.

These standalone mappings use Slang and Yosys 0.62 with `synth_xilinx -family xcup -flatten -noiopad`, DSP inference enabled, `check -assert` and a DSP48 rejection assertion. LUT sums LUT1–6 and FF sums FDRE and FDSE. B=4 lowers right shifts with generic techmap before synthesis to avoid a quadratic resource-sharing search across independent lanes. The vector unit uses three RAMB18E2s. Check the URAM byte-enable and BRAM address resizing warnings in Vivado.

## Reproduction

Use the [v1 fixture instructions](R1_DIRECT32_LOG8.md#signoff-and-reproduction) for the pinned model, Log8 ports, constants and independent gold file. Use a fresh scratch directory. Run from the repository root with Verilator 5.044 and Icarus from LibreLane 3.0.17, host G++ with AVX2 and OpenMP, and Yosys with Slang.

```bash
src=hardware/r1_f2/log8
export OMP_NUM_THREADS=2 HF_HUB_OFFLINE=1
bash "$src/wide.sh" "$work/v1" "$ports" "$constants" system
R1_LOG8_V2=1 bash "$src/projections.sh" "$work/waves" "$ports"
for mode in system atg; do
    R1_LOG8_V2=1 bash "$src/wide.sh" "$work/$mode" "$ports" "$constants" "$mode"
done
bash "$src/batch.sh" "$work"
for target in direct32 log8 k2 b4 vector; do
    bash "$src/map.sh" "$target" "$work/$target.json"
done
python -m hardware.r1_f2.log8.evidence_v2 "$work" "$ports" "$work/v1" "$gold" > "$work/report.json"
python -m pytest -q tests/test_r1_direct32{,_log8,_log8_v2,_signoff}.py
```

## Local staging and board checks

Use a fresh pinned HDK checkout for each variant. The [overlay](../../hardware/r1_f2/overlay.py) selects v2 explicitly. It stages 16 Direct32 banks, vector preload, guarded reset, wide scratch, Log8, K2 and the v2 vector RTL. The `direct32` and `direct32_log8` controls keep their original signatures and sources. Run these checks locally with no AWS resources.

```bash
python3 -m hardware.r1_cloud.prepare "$fresh_hdk" direct32_log8_v2
bash hardware/r1_f2/check_overlay.sh "$fresh_hdk" "$work/control"
bash hardware/r1_f2/check_native.sh "$fresh_hdk" "$work/native"
python3 hardware/r1_f2/stage.py --log8 "$ports" "$fixture"
R1_TEST_HDK="$pinned_hdk" python -m pytest -q tests/test_r1_direct32{,_log8,_log8_v2,_signoff}.py tests/test_r1_stripe.py
```

The [preflight](../../hardware/r1_f2/stage.py) pins the canonical `log8.json` from the [v1 evidence](R1_DIRECT32_LOG8.json), checks the sizes and SHA-256 digests of all 32 sparse files and checks the 8,589,941,672-byte DDR fixture. Both versions use the same file format and manifest signature `4c384431`. OCL register `0x520` distinguishes the hardware revisions before and after clock release.

| Build variant | OCL value | Board environment |
|---|---|---|
| `direct32_log8` | `0x4c384431` | `R1_LOG8=1` |
| `direct32_log8_v2` | `0x4c384432` | `R1_LOG8=1 R1_LOG8_V2=1` |

For a future Vivado 2025.2 build, pass `direct32_log8_v2` as the third argument to [build_hbm32.sh](../../hardware/r1_cloud/build_hbm32.sh). It runs the HDK control test, builds with H0 and invokes the [routed audit](../../hardware/r1_cloud/direct32_signoff.py). Require the matching checkpoint digest, v2 completion marker, 16 K2 pairs, one vector unit, 618 width-36 scratch blocks and zero R1 DSPs. All [four release blockers](R1_HARDWARE_HANDOFF.md#3-fpga--close-direct32-signoff-before-board-testing) still apply. Check FIFO exceptions and endpoint timing, reset and CDC, scratch mapping and DRC, and clock coverage. Require routing, setup, hold, pulse width and skew checks to pass.

**Board release remains on hold.** After physical signoff and vendor reset qualification, [board.sh](../../hardware/r1_cloud/board.sh) takes the approved global image ID and one directory containing `log8.json`, `port00.bin` through `port31.bin` and `constants.bin`. Log8 selects Direct32 and HBM32 automatically. The [host](../../hardware/r1_f2/host.c) checks window aliasing, writes each active 24,640- or 143,424-byte prefix at its sparse offset and writes DDR. A second pass compares every transferred byte before launch.

Require status `0x2f`, tokens 692 and 151649, 96,672,352 total beats and all 32 counters. Ports 0–15 must each deliver 3,107,636 beats, 16–23 must deliver 2,935,156 and 24–31 must deliver 2,933,616. Record `upload_ms`, `verify_ms`, `launch_to_done_ms` and hardware cycles. The [mock SDK](../../tests/test_r1_stripe.py) exercises the full sparse schedule with synthetic tags and a small DDR file. Local checks establish neither routed timing nor board performance.

## Physical AWS F2 build and board run · 21 December 2026

**Measured on physical AWS `f2.6xlarge` (VU47P HBM2, private AFI `afi-0204ef99f0276117b` / `agfi-0cc6467295a5605cf`).** Three fresh-reload runs of the two-decision fixture (`prompt 151646`, `R1_HBM32=1 R1_DIRECT32=1 R1_LOG8=1 R1_LOG8_V2=1`) all passed with status `0x2f` (zero denied commands, zero protocol/timeout errors), exact tokens **692 151649**, and exact **96,672,352** weight beats across all 32 native HBM2 ports (`3,107,636` × 16, `2,935,156` × 8, `2,933,616` × 8):

| Run | Status | Tokens | Weight beats | Hardware cycles (100 MHz) | `upload_ms` | `verify_ms` | `launch_to_done_ms` |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | `0x2f` (`R1 PASS`) | `692 151649` | `96,672,352` | `23,735,982` | `4,147.81` | `4,269.21` | **`237.985`** |
| 2 | `0x2f` (`R1 PASS`) | `692 151649` | `96,672,352` | `23,736,326` | `4,178.70` | `4,386.15` | **`238.203`** |
| 3 | `0x2f` (`R1 PASS`) | `692 151649` | `96,672,352` | `23,735,705` | `4,158.15` | `4,363.18` | **`237.863`** |

- **Speedup vs prior physical F2 board run:** Median `launch_to_done_ms = 237.985 ms` (**`47.78×` faster** than the [earlier 50 MHz single-stream diagnostic](R1_CLOUD.md) at `11,371 ms`; `~119 ms/decision`, `~8.4 decisions/s`, within `4.55×` of the `52.28 ms` RTX 4090 baseline at `11 W` Vccint average / `12 W` max measured by `fpga-describe-local-image -S 0 -H -M`).
- **Physical vs ATG simulation cycles:** Hardware executed in `23.74M` cycles (100 MHz) vs `14.64M` ideal-memory ATG cycles (`~1.62×` real HBM2/DDR4 memory wait factor).
- **Vivado 2025.2 routed build (`cl_mem_perf.2026_12_21-111440.post_route.dcp`, SHA-256 `23a885681eea8b9b46647a0f03bfbddd2289ef1be612f30aa16b43cec5a2ecbe`, recipes `A1/B2/C0/H0`):**
  - `check_native.sh` (XSim) and `test_r1_control` (`R1 OCL accepted writes=1 reads=4`, `R1 CONTROL PASS`) both passed prior to synthesis.
  - **Routed timing (also confirmed in AWS AFI `timing_summary.rpt`):** `641,169 / 641,169` nets routed (`0` errors), **`WNS = +0.017 ns / TNS = 0.000 ns`** (`855,225` endpoints), **`WHS = +0.004 ns / THS = 0.000 ns`** (`853,743` endpoints), **`WPWS = 0.000 ns`** (`354,297` endpoints).
  - **Routed utilization (`hierarchy.rpt`):** `CL_DRAM_HBM_DMA_AXI_MSTR` (`r1_shell`): **`240,156` LUTs** (`18.4%` of VU47P), `120,641` FFs, `638` RAMB36, `170` URAM288, **`0` DSPs**. `CL_HBM`: `14,034` LUTs, `31,498` FFs, `4` RAMB36, **`0` DSPs**.
- **Strict `direct32_signoff.py` audit disclosure:** All four R1 design blockers cleared: `overridden_dpo = 0`, `payload = 10,785/10,785` positive (`worst_ns = +0.839 ns`), `REQP-1773 = 0` (`wide = 618`), `log8_v2 = {pairs: 16, vectors: 1, R1_DSPs: 0}`, `physical = true`. The script still reported `verdict = "FAIL"` on two global shell-inclusive counters: `clock` (`35` encrypted AWS PCIe shell `no_clock` pins + `883` constant-clock AWS `CL_VIO_ILA` endpoints — `0` in R1) and `critical_cdc = 34` (`26` in AWS Shell/DDR/Debug Bridge + `8` R1 `CDC-11` fanout warnings where single-bit shell resets or steady-state `hbm_ready` feed two XPM synchronizers; `0` unsynchronized R1 CDCs). Both EC2 instances (`r7i.4xlarge` builder `i-0d68b6be31528b46e` and `f2.6xlarge` `i-01539a14c25944872`) were terminated and the temporary S3 bucket deleted; private AFI `agfi-0cc6467295a5605cf` is retained.

## Physical AWS F2 Combo 1 clean-CDC build and board run · 22 December 2026

**Measured on physical AWS `f2.6xlarge` (VU47P HBM2, private AFI `afi-0cdbcc68eb52d40b3` / `agfi-0d3124de1dfde29ed`).** This build combines the shared-capture reset guard refactor (`hardware/r1_f2/reset_candidate/{guard.sv,kernel.svh}`, which eliminated all `8` R1 `CDC-11` fanout findings) with Combo 1 timing closure (`PIPE=1` activation-encode register stage in `hardware/r1_f2/log8/core.sv` and `R1_SCRATCH_L2` final 64-bit output register in `hardware/r1_f2/scratch_candidate/r1_scratch_candidate.sv`, commit `6c10387`). Three fresh-reload runs of the two-decision fixture (`prompt 151646`, `R1_HBM32=1 R1_DIRECT32=1 R1_LOG8=1 R1_LOG8_V2=1`) all passed with status `0x2f`, exact tokens **692 151649**, exact **96,672,352** weight beats across all 32 native HBM2 ports (`3,107,636` × 16, `2,935,156` × 8, `2,933,616` × 8), and zero protocol or timeout errors:

| Run | Status | Tokens | Weight beats | Hardware cycles (100 MHz) | `upload_ms` | `verify_ms` | `launch_to_done_ms` |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | `0x2f` (`R1 PASS`) | `692 151649` | `96,672,352` | `24,417,501` | `4,215.40` | `4,318.40` | **`244.314`** |
| 2 | `0x2f` (`R1 PASS`) | `692 151649` | `96,672,352` | `24,419,262` | `3,765.28` | `4,409.88` | **`244.502`** |
| 3 | `0x2f` (`R1 PASS`) | `692 151649` | `96,672,352` | `24,419,891` | `3,718.64` | `4,442.69` | **`244.411`** |

- **Latency & power vs Baseline 1 (21 December) and diagnostic control:** Median `launch_to_done_ms = 244.411 ms` (`+2.70%` vs Baseline 1 `237.985 ms`, matching the pre-registered `244–246 ms` expectation from adding the two pipeline registers; **`46.52×` faster** than the [earlier 50 MHz single-stream diagnostic](R1_CLOUD.md) at `11,371 ms`; `~122.2 ms/decision`, `~8.18 decisions/s`, `4.68×` slower than the `52.277 ms` RTX 4090 baseline). Measured FPGA `Vccint` power (`fpga-describe-local-image -S 0 -H -M`) was **`10 W` average / `10 W` last / `12 W` max**.
- **Physical vs ATG simulation cycles:** Hardware executed in `24.42M` cycles (100 MHz) vs `15.32M` ideal-memory Combo 1 ATG cycles (`1.594×` real HBM2/DDR4 memory wait factor).
- **Vivado 2025.2 routed build (`cl_mem_perf.2026_12_22-103717.post_route.dcp`, SHA-256 `8b353ac3a98036365cea82b1f3165072d27a42e37f261199c78bed069f1dd649`, recipes `A1/B2/C0/H0`):**
  - `check_native.sh` (XSim) and `test_r1_control` (`R1 OCL accepted writes=1 reads=4`, `R1 CONTROL PASS`) passed prior to synthesis.
  - **Routed timing (also confirmed in AWS AFI `2026-12-22T13:08:40.371Z_timing_summary.rpt`):** `643,598 / 643,598` nets routed (`0` errors), **`WNS = +0.042 ns / TNS = 0.000 ns`** (`0 / 864,607` failing), **`WHS = +0.010 ns / THS = 0.000 ns`** (`0 / 863,125` failing), **`WPWS = 0.000 ns`** (`0 / 363,158` failing). Per-domain worst setup: **`core_setup` (100 MHz) = `+0.848 ns`** (worst path touching R1 = **`+1.264 ns`**, up from `-0.133 ns` in the unpipelined clean-CDC AM build and `+0.017 ns` in Baseline 1), **`main_setup` (250 MHz) = `+0.042 ns`**, **`hbm_setup` (450 MHz) = `+0.091 ns`**.
  - **Routed utilization (`hierarchy.rpt`):** `CL_DRAM_HBM_DMA_AXI_MSTR` (`r1_shell`): **`236,992` LUTs** (`18.18%` of VU47P, `-3,164` LUTs vs Baseline 1), `129,409` FFs, `638` RAMB36, `170` URAM288, **`0` DSPs**. `CL_HBM`: `13,859` LUTs, `31,210` FFs, `4` RAMB36, **`0` DSPs**.
- **Strict `direct32_signoff.py` scoped audit disclosure:** **`r1_scope` is completely clean (`critical_cdc = 0`, `clock = {no_clock: 0, constant_clock: 0, unconstrained_internal_endpoints: 0}`)**, along with `overridden_dpo = 0`, `payload = 10,785/10,785` positive (`worst_ns = +0.504 ns`), `REQP-1773 = 0` (`wide = 618`), `log8_v2 = {pairs: 16, vectors: 1, R1_DSPs: 0}`, `physical = true`. The global shell-inclusive verdict remains `verdict = "FAIL"` solely on `aws_shell_scope` (`critical_cdc = 26`, `no_clock = 35`, `constant_clock = 0`, `unconstrained_internal_endpoints = 883` overlapping `883` constant-clock exclusions; `fully_hidden_in_shell = {critical_cdc: 4, no_clock: 35, unconstrained_internal_endpoints: 779}`). Both EC2 instances (`r7i.4xlarge` builder `i-019dccd7c24e1655d` and `f2.6xlarge` `i-058898380ffc1a9c1`) were terminated and temporary S3 bucket `eml-r1-log8-v2-combo1-777772035765` deleted; private AFI `afi-0cdbcc68eb52d40b3` / `agfi-0d3124de1dfde29ed` is retained (`available`).
