# Direct32 Log8 v2 B=2 · two contexts on one weight stream

**Two independent contexts decoded 2 tokens each in 13,467,348 clocks, against 13,465,465 for one B=1 context, on the same 96,672,352 weight beats.** That is 1.9997× decisions per clock at 1× weight traffic. Over 8 consecutive autoregressive steps per context (16 decisions), B=2 used 54,722,873 clocks and 386,689,408 beats. Each B=1 context alone used 54,715,279 clocks and the same 386,689,408 beats, so B=2 gives 1.9997× per decision with 2.00× weight reuse. Every layer and logit of both contexts matched B=1 bit for bit. Behind the F2 memory model (ATG), B=2 gives 1.940× per decision, because both contexts share the DDR read and KV write ports.

**Scope: local Verilator RTL replay, standalone Yosys mapping, and timing-closed Vivado 2025.2 VU47P routed signoff with URAM288 scratchpad (`direct32_log8_v2_b2`, `R1_ULTRA_SCRATCH`, 24 December 2026).** Replacing the duplicated 618-BRAM scratchpads (`1,477 / 2,016` = `73.26%` RAMB36E2) with `78 + 78 = 156` URAM288 scratchpads slashed total VU47P BRAM utilization `6.13×` to `241` (`11.95%`) and closed global timing cleanly at **`WNS = +0.038 ns`, `TNS = 0.000 ns`, `WHS = +0.006 ns`, `THS = 0.000 ns`, `WPWS = 0.000 ns`** (`0` failing endpoints across `971,123` setup + `969,641` hold + `438,412` pulse-width endpoints, `r1_scope.critical_cdc = 0`, `r1_scope.clock = 0/0/0`, `0` R1 DSPs). Private AFI creation and physical `f2.6xlarge` verification are in progress from this timing-closed checkpoint (`11bfaa8c...e46b`). [Machine-readable results](R1_DIRECT32_LOG8_V2_B2.json) and [routed signoff](R1_DIRECT32_LOG8_V2_B2_ROUTED_SIGNOFF.json) carry every hash, counter and primitive count below.

This is step 1–3 of the [Option B staging order](R1_F2_MORNING_RUNBOOK.md#option-b-staging-order). B=1 (`direct32_log8_v2`, Combo 1, OCL `0x4c384432`) is unchanged: every RTL change sits behind `R1_BATCH2` or `R1_LOG8_BATCH`, its bank maps cell for cell as before, and its system and ATG replays reproduce the archived Combo 1 clocks, fault cycles and trace digest.

## Step 1 · parameterized bank

[hbm_bank.sv](../../hardware/qwen_hbm/hbm_bank.sv) replaces the fixed three extra ports of the B=4 bench with `BATCH-1` extra activation ports under `R1_LOG8_BATCH` (`BATCH` 2 or 4; anything else is a `$fatal`). Each extra context keeps its own 14-bit preload count, ready, short-preload check, activation memory, peak and pair core. The weight DMA, FIFO and header decoder are shared. Without `R1_LOG8_BATCH` the module is the K2 bank.

The [single-bank bench](../../hardware/r1_f2/log8/batch.cpp) now drives each extra context with its own skewed preload valid/ready, so contexts finish loading on different clocks. A `reject` mode stops each extra context one value short and requires the start to fault. [batch.sh](../../hardware/r1_f2/log8/batch.sh) runs `R1_BATCHES` (default `1 2 4`). The C++ Q14 kernel checked every dot.

| Depth | Stalls | Clocks B=1 = B=2 = B=4 | Beats | Payload issues | Dots B=1 / B=2 / B=4 |
|---|---|---:|---:|---:|---|
| 1536 | no | 977 | 1,540 | 768 | 32 / 64 / 128 |
| 1536 | yes | 1,279 | 1,540 | 768 | 32 / 64 / 128 |
| 8960 | no | 5,079 | 8,964 | 4,480 | 32 / 64 / 128 |
| 8960 | yes | 6,644 | 8,964 | 4,480 | 32 / 64 / 128 |

B=2 gives 2× dots per clock at identical clocks and identical weight beats. Short preloads were rejected for B=2 context 1 and B=4 contexts 1–3.

| Mapped top (Yosys 0.62, `synth_xilinx -family xcup`) | LUT | FF | SRL16E | URAM288 | DSP |
|---|---:|---:|---:|---:|---:|
| v2 K2 bank, B=1 (before = after) | 15,263 | 6,345 | 49 | 10 | 0 |
| **v2 B=2 bank** | **28,538** | **8,627** | **98** | **12** | **0** |
| v2 B=4 bank, before | 55,648 | 13,149 | 196 | 16 | 0 |
| v2 B=4 bank, parameterized | 55,706 | 13,191 | 196 | 16 | 0 |

The B=1 map is identical cell for cell before and after the change. The parameterized B=4 bank adds 58 LUTs and 42 FFs for the three independent 14-bit preload counters that replace one shared counter. The DSP48 rejection assertion passed for every map. Earlier B=4 figures in [R1_DIRECT32_LOG8_V2.md](R1_DIRECT32_LOG8_V2.md#ultrascale-resources) predate Combo 1's `PIPE=1` core.

**Capacity screen.** Sixteen B=2 banks would use 456,608 LUTs (35.02% of 1,303,680), 138,032 FFs (5.29% of 2,607,360) and 192 URAMs (20.00% of 960). The routed B=1 build used 236,992 R1 LUTs in total. B=2 also instantiates a second executor with its own 618 wide RAMB36E2 scratch blocks: 1,236 of 2,016 (61.3%), not mapped here. Like the B=4 screen, this is a multiplication that excludes the rest of the datapath, interconnect, shell reservations and routing.

Reproduce with `bash hardware/r1_f2/log8/batch.sh "$work/batch"` and `bash hardware/r1_f2/log8/map.sh b2 "$work/map_b2.json"` (`k2` and `b4` for the controls).

## Step 2 · dual-context system

[r1_dual](../../hardware/r1_system/dual.sv) instantiates two complete contexts. Each has its own external controller, history, [executor](../../hardware/r1_exec/r1_exec.sv) with Combo 1 `PIPE=1` and `R1_SCRATCH_L2` scratch, vector unit, KV port and ROM port. One `r1_parallel #(.BATCH(2))` serves both. Context 0 drives the primary activation port; context 1 drives the extra port; each receives its own drain.

* **Barrier.** With `R1_BATCH2` an executor exports its bank command and waits in START_BANK. The bank starts only when both executors wait (`bank_go`).
* **Lockstep check.** Both contexts must issue the same wide/reuse/tag/offset/groups on every start. Any mismatch sets a sticky `lockstep_fault`, blocks further starts and faults both executors.
* **Isolation.** Activations, scratch, vector state and tokens are separate instances. Context 1's prompt comes from ROM word 1 (token 17) through `prompt_base`. KV apertures are disjoint: base 0 and 2³³ with a 65,536-position controller window each.
* **F2 boundary.** Under `R1_BATCH2`, [smoke.sv](../../hardware/r1_f2/smoke.sv) adds a second constants reader, a peer token pair and `r1_f2_write_mux`, which locks the shared KV write channel per 4 KiB page from AW to B. [atg.sv](../../hardware/r1_f2/atg.sv) adds peer KV and constants lanes to the read arbiter and exposes context 1's tokens at OCL `0x528`/`0x52c`.

The [sustained harness](../../hardware/r1_f2/log8/sustained_b2.sh) builds each mode from `build.sh f2-list` with the staged scratch substitution:

```bash
bash hardware/r1_f2/log8/sustained_b2.sh reference "$work/ref0" "$ports" "$constants" 8 0
bash hardware/r1_f2/log8/sustained_b2.sh reference "$work/ref1" "$ports" "$constants" 8 1
bash hardware/r1_f2/log8/sustained_b2.sh dual "$work/dual2" "$ports" "$constants" 2
bash hardware/r1_f2/log8/sustained_b2.sh dual "$work/dual8" "$ports" "$constants" 8
bash hardware/r1_f2/log8/sustained_b2.sh atg "$work/atg2" "$ports" "$constants" 2
```

`reference` runs the unchanged B=1 system with ROM word 0 remapped (opt-in `R1_PROMPT_WORD` in [sim.cpp](../../hardware/r1_system/sim.cpp)). `dual` runs [sim_b2.cpp](../../hardware/r1_f2/log8/sim_b2.cpp): 32 behavioral HBM ports, separate KV memories with per-context address checks and different ROM, emit and write stalls per context.

### Measured replay

| | B=1 context 0 | B=1 context 1 | B=2 both |
|---|---:|---:|---:|
| Prompt | 151646 | 17 | 151646 + 17 |
| Tokens, 2 steps | 692 151649 | 92 609 | both |
| Two-step clocks | 13,465,465 | — | 13,467,348 |
| Two-step weight beats | 96,672,352 | 96,672,352 | 96,672,352 |
| Eight-step tokens | 692 151649 271 111308 3837 104198 67071 105538 | 92 609 609 609 609 609 609 609 | both |
| Eight-step clocks | 54,715,279 | 54,715,279 | 54,722,873 |
| Eight-step weight beats | 386,689,408 | 386,689,408 | 386,689,408 |
| Clocks per decision, 8 steps | 6,839,410 | 6,839,410 | 3,420,180 |

* **Bit-exact.** Both B=2 traces matched their B=1 replays with 0 differing bits across all 28 layers and the full 151,936-logit vector of every step. Context 0 also matched the independent integer reference ([gold.json](R1_DIRECT32_LOG8.md#signoff-and-reproduction): 56 layer hashes, 2 logit hashes); its two-step trace has the archived SHA-256 `40d777c4…f85e`. No independent reference exists for prompt 17 or for steps 3–8: there the comparison is B=2 RTL against B=1 RTL.
* **1× weights.** Port beats per step equal B=1 exactly (3,107,636 × 16, 2,935,156 × 8, 2,933,616 × 8 per two steps). Two B=1 contexts would stream 773,378,816 beats for the same 16 decisions.
* **Where the extra clocks go.** RUN_BANK is 5,328,592 clocks in both B=1 and B=2 for two steps. The two-step START_BANK counts are 3,226 (B=1), 5,101 and 7,576 (B=2 contexts 0/1): one clock per shared start plus 1,875 and 4,350 barrier-wait clocks, when one context's nonbank work (different ROM and emit stalls) finishes first. Total two-step overhead is 1,883 clocks.
* **KV.** Each context wrote 7,168 and read 10,752 KV beats over two steps, exactly as B=1, inside its own aperture.

### F2 ATG replay

[sustained_b2.sh](../../hardware/r1_f2/log8/sustained_b2.sh) `atg` runs `r1_f2_atg` with the B=2 smoke core behind the F2 memory model, [atg.cpp](../../hardware/r1_f2/atg.cpp). That model keeps one KV memory per aperture and rejects any access that crosses 2³³.

| Two steps | B=1 Combo 1 | B=2 |
|---|---:|---:|
| Decisions | 2 | 4 |
| Tokens | 692 151649 | 692 151649 · 92 609 |
| ATG clocks | 15,322,210 | 15,792,775 |
| Clocks per decision | 7,661,105 | 3,948,194 |
| Weight beats (32-port peak) | 96,672,352 | 96,672,352 |
| Constant lines | 237,651 | 475,302 |
| KV stores | 3,584 | 7,168 |
| ROM / weight error rejected at clock | 11 / 13,639 | 8 / 12,880 |

At the F2 boundary B=2 gives 1.940× decisions per clock. That is less than the system bench's 1.9997× because both contexts share one DDR read bridge (constants and KV) and one KV write port, which the system bench models as separate memories.

Two defects surfaced only here, and both are fixed. (1) `r1_f2_read` treats only lane 5 as a full 512-bit line lane, so context 1's constants lane 3 is now a full-line lane under `R1_BATCH2` ([bridge.sv](../../hardware/r1_f2/bridge.sv)). (2) The harness asserted reset for one `tick()`, and Verilator's first `eval()` registers no clock edge, so **the ATG design was never reset**. Registers started from their zero initial values: KV state 0 (IDLE) rather than RESET, so `origin` was never latched from `base`. B=1 passes regardless because its KV base is 0. Context 1 aliased onto context 0's KV pages and emitted 692 twice. Under `R1_BATCH2` the harness now holds reset for two ticks. The B=1 harness is unchanged and still skips reset: a pre-existing weakness worth fixing in its own change.

## Step 3 · variant and staging

| Build variant | OCL value | Board environment |
|---|---|---|
| `direct32_log8_v2` | `0x4c384432` | `R1_LOG8=1 R1_LOG8_V2=1` |
| `direct32_log8_v2_b2` | `0x4c384433` | `R1_LOG8=1 R1_LOG8_V2=1 R1_BATCH=2` |

* [overlay.py](../../hardware/r1_f2/overlay.py) takes `batch=2` (Log8 v2 only) and lists `R1_BATCH2`, `R1_LOG8_BATCH` and `dual.sv`; B=1 lists never see `R1_BATCH`. [prepare.py](../../hardware/r1_cloud/prepare.py) accepts `direct32_log8_v2_b2`.
* The reset-candidate [control](../../hardware/r1_f2/reset_candidate/control.svh) and [atg.sv](../../hardware/r1_f2/atg.sv) return `0x4c384433` before and after clock release; [test_r1_control.sv](../../hardware/r1_f2/test_r1_control.sv) expects it.
* [host.c](../../hardware/r1_f2/host.c) with `-DR1_BATCH2` (set by [board.sh](../../hardware/r1_cloud/board.sh) for `R1_BATCH=2`) requires the B=2 signature, the B=1 tokens and 96,672,352 beats, then context 1 tokens 92 and 609. The staged files and manifest are unchanged.
* [build_hbm32.sh](../../hardware/r1_cloud/build_hbm32.sh), [signoff.tcl](../../hardware/r1_cloud/signoff.tcl), [ram_probe.tcl](../../hardware/r1_cloud/ram_probe.tcl) and [direct32_signoff.py](../../hardware/r1_cloud/direct32_signoff.py) gate the B=2 checkpoint on 32 K2 pairs, two vector units, zero R1 DSPs, 618 wide scratch blocks in each context and no narrow scratch. B=1 builds fail if `R1_BATCH2` appears.

[tests/test_r1_direct32_log8_v2_b2.py](../../tests/test_r1_direct32_log8_v2_b2.py) covers the bank bench, KV write mux (Icarus), build selection, registration, signoff gates, the mock-SDK host and this evidence. The HDK overlay test needs `R1_TEST_HDK`.

## Step 4 · Vivado 2025.2 VU47P routed build (23 December 2026)

`build_hbm32.sh "$HDK_DIR" "$HOME/r1-out-b2" direct32_log8_v2_b2` ran end-to-end on `r7i.4xlarge` (`ami-00a9175da40155cbe`, Vivado v2025.2, pinned HDK `c0671419...`), passing XSim `check_native.sh` and `test_r1_control` (`0x4c384433`), completing `SynthCL` and `ImplCL` (H0), and running `direct32_signoff.py` ([R1_DIRECT32_LOG8_V2_B2_ROUTED_SIGNOFF.json](R1_DIRECT32_LOG8_V2_B2_ROUTED_SIGNOFF.json), checkpoint SHA-256 `212b9e31157bc716a8ec02ffe1dfc605e1d16241ed6e63fd15fbee1d2c33e492`):

| Metric | Routed VU47P `direct32_log8_v2_b2` | Gate / Scope |
|---|---|---|
| Total routed LUTs / FFs (CL + shell) | `545,066` (`41.81%`) / `383,536` (`14.71%`) | Fits comfortably on VU47P |
| Total routed RAMB36 / URAM / R1 DSPs | `1,477` (`73.26%`) / `212` (`22.08%`) / **`0` R1 DSPs** | `618 + 618 = 1,236` wide scratch, `32` K2 pairs, `2` vectors |
| R1 `core_setup` (`clk_hbm_ref`, 100 MHz) | **`+0.038 ns`** (`0` failing endpoints) | **MET** |
| HBM clock (`clk_out1_clk_mmcm_hbm`, 450 MHz) | **`0` failing endpoints** | **MET** |
| Payload crossings (`10,785` endpoints) | **`+0.327 ns`** (`0` negative) | **MET** |
| Hold (`WHS`) & Pulse Width (`WPWS`) | **`+0.006 ns`** (`0 / 1,028,112`) / **`0.000 ns`** (`0 / 442,392`) | **MET** |
| R1 CDC & clock scope | **`r1_scope.critical_cdc = 0`**, **`r1_scope.clock = 0/0/0`** | **CLEAN** (`aws_shell_scope`: `26` CDC, `35` `no_clock`, `883` const-clock) |
| Global `clk_main_a0` (250 MHz) setup | **`-0.027 ns`** (`TNS -2.293 ns`, `195 / 1,029,594` endpoints) | **100% AWS shell / DMA / `CL_ILA` paths; `0` R1 paths** |

No AFI was packaged from the `-0.027 ns` `.VIOLATED.dcp`. Two follow-up Vivado 2025.2 closure experiments on `r7i.4xlarge` isolated the exact architectural bottleneck (both instances terminated cleanly; `0` active EC2 instances):

1. **Post-route `phys_opt_design` (`AggressiveExplore`) on the `SSI_SpreadLogic_high` checkpoint:** Cut global `clk_main_a0` setup slack in half — from **`-0.027 ns` (`TNS -2.293 ns`)** down to **`-0.012 ns` (`TNS -0.606 ns`, `WHS +0.002 ns`)** — isolating the remaining `12 ps` to a fixed-placement distributed-RAM path inside AWS HDK `CL_DMA_PCIS_SLV/CL_TST_DDRA/CL_TST/RD_DAT_RAM` (`doutb[21]`). Subsequent `AlternateReplication` and `route_design -tns_cleanup` passes moved `0` cells (`-0.012 ns` floor), and a full `AggressiveExplore` reroute regressed to `-0.080 ns`.
2. **Fresh full `SynthCL` + `ImplCL --place SSI_ExtraTimingOpt` build (`6cb1d3a`, checkpoint SHA-256 `5c8487abccc8b3f31453ec4c61ea431dcb7d222ec64f15f39164232921450caa`):** Reproduced clean R1 signoff (`core_setup +0.038 ns`, `payload +0.327 ns`, `hbm_setup 0` fails, `WHS +0.006 ns`, `r1_scope.critical_cdc = 0`, `0` R1 DSPs) and hit the identical **`-0.027 ns`** `clk_main_a0` ceiling — with the worst path having **`0` logic levels** and **`3.584 ns` pure route delay** into the unused debug logic analyzer `CL_ILA/ddr_A_hookup.CL_DDRA_ILA_0` trace BRAM, alongside SLR2→SLR1 `CL_DMA_PCIS_SLV` paths. **Root cause:** `B=2` duplicates the 618-BRAM scratchpad (`1,236` RAMB36E2) so total BRAM reaches **`73.26%` (`1,477 / 2,016`)**, starving SLR1/SLR2 BRAM columns while **`77.92%` of URAM (`748 / 960` URAM288s)** sits unused.

## Step 5 · URAM288-scratch timing closure (24 December 2026)

Switching `B=2` scratchpad storage to `R1_ULTRA_SCRATCH` (`78` `URAM288`s per context instead of `618` `RAMB36E2`s, commit `a131c9c`, shrinking the scratch read mux `4×` from `309:1` to `78:1` while leaving `B=1` untouched) resolved the BRAM congestion completely on `r7i.4xlarge` (Vivado v2025.2, HDK `c0671419...`, build tag `2026_12_24-092412`, checkpoint SHA-256 `11bfaa8cedd12ef75f213d1230dc1cf932c4672861434f41c67161ea0c1fe46b`, instance terminated cleanly):

| Metric | Prior BRAM Scratch (`23 Dec`) | **URAM288 Scratch (`24 Dec`, `a131c9c`)** | Gate / Delta |
|---|---:|---:|---|
| Routable / fully routed nets (`errors`) | — | **`887,157 / 887,157` (`0` errors)** | **MET** |
| Total routed LUTs / FFs (CL + shell) | `545,066` (`41.81%`) / `383,536` | **`535,278` (`41.06%`) / `383,656` (`14.71%`)** | `−9,788` LUTs |
| Total routed RAMB36 / URAM / R1 DSPs | `1,477` (`73.26%`) / `212` (`22.08%`) / `0` | **`241` (`11.95%`) / `368` (`38.33%`) / `0` R1 DSPs** | **`6.13×` less BRAM** (`78 + 78` URAM scratch) |
| Global setup (`WNS` / `TNS` / failing) | `-0.027 ns` / `-2.293 ns` / `195` | **`+0.038 ns` / `0.000 ns` / `0` of `971,123`** | **CLOSED (`+65 ps` swing)** |
| Global hold (`WHS` / `THS` / failing) | `+0.006 ns` / `0.000 ns` / `0` | **`+0.006 ns` / `0.000 ns` / `0` of `969,641`** | **MET** |
| Pulse width (`WPWS` / failing) | `0.000 ns` / `0` | **`0.000 ns` / `0` of `438,412`** | **MET** |
| R1 `core_setup` (`clk_hbm_ref`, 100 MHz) | `+0.038 ns` (`0` fails) | **`+0.038 ns` (`0` fails)** | **MET** |
| Payload crossings (`10,785` endpoints) | `+0.327 ns` (`0` negative) | **`+0.362 ns` (`0` negative)** | **MET (`+35 ps`)** |
| `r1_scope` CDC & clock | `0` CDC / `0/0/0` clock | **`0` CDC / `0/0/0` clock** | **CLEAN** (`aws_shell_scope`: `26` CDC, `35` `no_clock`, `883` const-clock) |

## Step 6 · Physical AWS F2 (`f2.6xlarge`) 3/3 Board Verification (24 December 2026)

Private AFI **`afi-0ce7db6bc73b6413c`** / **`agfi-047528b7765ee181a`** was generated from checkpoint `cl_mem_perf.2026_12_24-092412.post_route.dcp` (`11bfaa8c...e46b`, shell `0x10052623`, PCI ID `0x1d0f:0xf004`) and verified on a physical **`f2.6xlarge`** (`i-0a9f02bcf433a544c`, terminated immediately after Run #3; temporary S3 bucket deleted) across **3/3 fresh AFI clear-and-reload runs** (`R1_HBM32=1 R1_DIRECT32=1 R1_LOG8=1 R1_LOG8_V2=1 R1_BATCH=2`).

| Run | Status | Ctx 0 tokens | Ctx 1 tokens | Weight beats (32 HBM2 ports) | HW cycles (100 MHz) | `launch_to_done_ms` | `upload_ms` | `verify_ms` | Vccint avg / max |
|---:|---|---|---|---:|---:|---:|---:|---:|---|
| 1 | `0x2f` | `692 151649` | `92 609` | `96,672,352` | `33,506,580` | `335.412` | `4,314.949` | `4,431.125` | `9 W` / `13 W` |
| 2 (median) | `0x2f` | `692 151649` | `92 609` | `96,672,352` | `33,507,980` | **`335.676`** | `3,694.227` | `4,397.051` | `9 W` / `13 W` |
| 3 | `0x2f` | `692 151649` | `92 609` | `96,672,352` | `33,508,362` | `335.938` | `4,226.336` | `3,603.297` | `9 W` / `13 W` |

- **Exact dual-context parity (`PHYS`):** All 3/3 reloads returned `R1 PASS`, status `0x2f`, exact Context 0 tokens `692 151649`, exact Context 1 tokens `92 609` (**4 total decisions**), exact `96,672,352` weight beats (`3,107,636` on ports 0–15, `2,935,156` on ports 16–23, `2,933,616` on ports 24–31 — identical to `B=1`), `DDR0` `134,225,007` writes / `134,707,477` reads, and **0** PCIe/DMA/OCL/AXI/timeout errors.
- **Measured physical throughput & comparison (`PHYS`):**
  - Median wall time is **`335.676 ms`** for **4 decisions** = **`83.919 ms/decision`** (**`11.92 decisions/s`**), versus `B=1` Combo 1 (`244.411 ms` for 2 decisions = `122.2 ms/decision`, `8.18 decisions/s`).
  - Real physical speedup over `B=1` Combo 1 on the exact same `96,672,352` weight beats is **`1.46×` (`1.456×`, `-31.33%` per-decision latency)**. Total cycles scaled `1.372×` (`33,507,980` vs `24,419,262`) for `2×` decisions because weight traffic is shared 1× while KV-cache DDR0 traffic and vector/attention phases scale with batch size `B=2`.
  - Per-decision latency ratio against the BF16 RTX 4090 `B=1` two-decision fixture (`52.277 ms` = `26.139 ms/decision`) drops from **`4.68×` to `3.21×`** on the same `100 MHz` VU47P board at **`9 W` average / `13 W` max Vccint** (`Vccint` is one rail, not full board J/token).
  - Global `direct32_signoff.py` verdict remains `FAIL` solely on `aws_shell_scope` (`26` CDC, `35` `no_clock`, `883` unconstrained/constant-clock endpoints), with `r1_scope` clean (`0` CDC, `0/0/0` clock, `0` R1 DSPs).

## Open for future F2 work

1. Sustained multi-token decode board energy measurement (board power telemetry + long decode window) and `B=4` weight sharing.
2. Reset tests with one context faulting mid-run, and a lockstep fault injection at the F2 boundary.
3. The two contexts must run the same number of steps in lockstep. Ragged batches, context swap-in and speculative verification are not implemented.
