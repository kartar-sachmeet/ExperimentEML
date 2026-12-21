# R1 on 32 native F2 HBM interfaces · 18 December 2026

The next FPGA candidate is **hbm32**. It uses all 32 AXI3 read interfaces in one design. The [corrected single-bus ref_h0 candidate](R1_LOCAL.md) remains a control. The [December 17 physical runs](R1_CLOUD.md) used the old image and returned 0xaf. The H0 build routed, but qualification remains on **HOLD**. No new board result is available.

## Two-decision result

The [full ATG replay](r1_hbm32/atg.txt) passed in **104,835,546 simulated clocks** with status 0x2f and tokens 692 and 151649. Every port delivered either 5,275,872 or 5,288,326 words. The 32 counters summed to 169,027,168 accepted 32-byte weight beats, matching the independent core count. All four readers accepted data together at peak. Two or more accepted data on 46,722,304 clocks. The legacy HBM_lines counter covers only the 512-bit bridge and correctly stayed at zero. DDR supplied 237,651 constant lines and accepted 3,584 KV stores.

The [previous buffered replay](r1_local/atg.txt) used 183,779,330 clocks. The difference is 42.96% fewer clocks, or 1.75× throughput at equal frequency **under different memory models**. In the new [testbench](../../hardware/r1_f2/atg.cpp) each physical interface can immediately supply the next beat after address acceptance. The old bridge used deterministic stalls. Physical HBM latency, switching, contention, clock crossings and routed timing are absent from this comparison. A hypothetical 100 MHz yields 1.048 s for both decisions and 5.16 GB/s of effective weight throughput. The isolated randomized test below separately exercises backpressure. Physical measurement is required for a speedup claim.

The first clean replay stopped with exit 143 after logging 90 million clocks. A separate HC run of the same Verilator binary completed successfully. The two negative controls stopped on injected ROM and weight faults.

## Address map and ownership

[Overlay preparation](../../hardware/r1_f2/native.py) replaces the traffic generator in [the pinned AWS HBM design](https://github.com/aws/aws-fpga/blob/c0671419010779e0ebcc136987ba2c8fd167b063/hdk/cl/examples/cl_mem_perf/design/cl_mem_hbm_axi4.sv). The checked revision sets MAP_PORT to 15. Its comment says channel zero. The original mux and two shared-port register slices stay in place. DDR constants and paged KV still use the original 512-bit AXI4 bridge. The core keeps 64 lanes, two banks, shared attention, the short executor, 14-bit weights and the corrected command crossing. The shared-bus line buffer is disabled because weights bypass that bus.

Each bank reads its own copy of both files. The [host](../../hardware/r1_f2/host.c) interleaves consecutive 32-byte words of each file over eight interfaces. The byte offset in the HBM aperture for word i of channel c in bank b is

```text
port = 8 * (2*b + c) + i % 8
offset = (port << 29) + 32 * floor(i / 8)
XDMA address = (1 << 36) + offset
```

| Port range | Bank | Original file |
|---|---:|---|
| 0–7 | 0 | channel0.bin |
| 8–15 | 0 | channel1.bin |
| 16–23 | 1 | channel0.bin |
| 24–31 | 1 | channel1.bin |

Each 512 MiB window receives 169,027,168 payload bytes plus 32 bytes of padding. Duplication spends 5,408,869,376 payload bytes in total and avoids arbitration between banks. Logical weight traffic is unchanged. Verify the address-to-pseudochannel locality on the actual image. Per-port counters measure delivery at the reader, not internal HBM switch paths.

Before timed upload the host writes 32 distinct 64-byte markers, one at the start of each window. It reads all markers back through shared DMA port 15 before replacing them with weights. This detects a missing high address bit between identical bank copies at the sampled offsets. Native reachability and locality still require separate evidence. After inference, each group of eight ports in bank 0 must report 5,288,326 deliveries on lanes 0–3 and 5,275,872 on lanes 4–7 for this fixture. Bank 1 reverses these counts. Checking each lane catches redistribution even when the total is correct.

Host DMA owns the shared path until the single accepted launch. Both writes and the full blocking readback must finish before launch. The [kernel adapter](../../hardware/r1_f2/hbm32_kernel.svh) synchronizes ownership into the HBM clock domain, then enables all read ports. It uses independent request and response FIFOs for each interface. Each FIFO holds 16 entries. No HBM writes are issued by R1. **Do not access HBM from the host after launch or reset one side mid-run.** Reload the slot before another run or after a timeout.

## Limits and evidence

The [distributor](../../hardware/r1_f2/hbm32.sv) splits a page-contained burst of up to 128 words into at most eight 16-beat AXI3 bursts. It restores the original word order, ID and logical RLAST. Each reader can have one logical request in flight, giving up to 32 independent physical bursts. Each reader consumes at most one 256-bit word per core clock. The four-reader ceiling at 100 MHz is 12.8 GB/s. The ideal 169,027,168-beat delivery floor is 422.568 ms, excluding computation and stalls. Port coverage alone cannot demonstrate saturation.

- [Local tests](r1_hbm32/checks.txt) exercised 8,256 legal page windows on four readers with deterministic random stalls, 32 outstanding physical bursts at peak, and six error cases. The direct control fixture bypasses the shell decoder. The two-clock mux test exercised the generated kernel and pinned mux with behavioral FIFOs and no vendor register slices. It checked 4,096 returns, backpressure, ID errors and response propagation. Neither test certifies the XPM implementation.
- Full-size mock SDK staging and byte readback passed in legacy and 32-port modes, including deliberate bad-image and corruption checks. The mock supplies synthetic status and timing. Reduced-file tests separately check each port against an independent byte layout.
- The integrated ATG passed Yosys checks before mapping. The [isolated distributor mapping](r1_hbm32/ports.json) used 3,522 LUTs, 2,020 FDREs and zero DSPs. The mapping excludes XPM FIFOs, AWS routing, shell and compute core. Check SLR crossings from the 32 return FIFOs to the four multiplexers during implementation.

## Reproduce offline

Use an executable scratch directory. Keep the pinned source checkout separate from the disposable overlay. The original files and their hashes remain those in [stage.py](../../hardware/r1_f2/stage.py).

```bash
python3 hardware/r1_f2/stage.py "$image" "$fixture"
bash hardware/r1_f2/check_hbm32.sh "$scratch/ports" map
R1_HBM32=1 bash hardware/r1_f2/check_host.sh "$sdk" "$scratch/host" "$image" "$fixture"
R1_HBM32=1 bash hardware/r1_f2/atg.sh "$scratch/replay" "$image" "$fixture"
R1_TEST_HDK="$hdk" python -m pytest -q -rs tests/test_r1_hbm32.py tests/test_r1_stripe.py
```

## Vivado qualification

The [builder evidence](r1_hbm32/vivado_control.txt) separates the native XPM test from the full HDK control simulation. The first HDK attempt counted one write and three reads, but the HBM SmartConnect reported five short-reset errors. The build stopped before synthesis. The [reset guard](../../hardware/r1_f2/hbm32_reset.svh) holds the converter until both clock domains have observed 32 edges after reset synchronization. The host sees HBM ready only after converter release and HBM initialization. The control test calls the HDK clock release task after FLR and requires a positive release indication. The integrated retry reached MMCM lock mask 0x151, released the converter and passed one write and three reads without simulator errors. Neither the initial simulation failure nor its fix establishes the cause of the old board status.

### Routed audit · 18 December 2026 · HOLD

Both local report archives match for `2026_12_18-090424`. The [audit record](r1_hbm32/vivado_control.txt) gives their digest and the checkpoint hash reported by the watcher. The checkpoint itself was outside this review. SynthCL selected R1_HBM32 with two banks. Synthesis and implementation completed with build exit 0. All 430,988 routable nets routed with zero routing errors.

| Routed timing scope | MHz | Setup WNS (ns) | Hold WHS (ns) | WPWS (ns) |
|---|---:|---:|---:|---:|
| Whole design | — | +0.091 | +0.007 | 0.000 |
| R1 clock `clk_hbm_ref` | 100 | +0.306 | +0.010 | 0.000 |
| H0 `clk_out1_clk_mmcm_hbm` | 250 | +0.241 | +0.013 | +0.890 |

The per-clock rows cover intra-clock paths. The setup and hold values in `core.txt` are global minima, both on `clk_main_a0`. TNS, THS and TPWS are zero with no failing checked endpoints. The R1 shell used zero DSPs. ImplCL reports one two-stack HBM interface with 32 AXI interfaces. The routed hierarchy includes the wrapper, converter, both shared slices and request and response FIFOs for every index 0–31. These establish structure only. Return-path SLR placement, physical address locality, delivery and bandwidth remain unverified.

**HC board operator · HOLD.** For `2026_12_18-090424`, the operator independently hashed both local routed checkpoints and matched them to `evidence/checkpoint.sha256` in the matching report archives. The reports confirm the four-reader HBM32 build with two banks and 32 AXI interfaces. CDC-10 rows 81, 520 and 666, incomplete timing coverage and REQP-1773 warnings remain unresolved. The operator stopped before packaging or AWS access and marked the run done. No AFI or instance was created and no physical counters or timings were collected.

**Checks before packaging**

- **CDC and reset.** Of 29 critical findings, CDC-10 rows 520 and 666 flag combinational logic before the asynchronous presets of `sync_main` and `sync_hbm`. The guard combines both active-low resets before synchronization. Row 81 flags the R1 `hbm_cross` ready input from main to reference clock. Its launch pin is hidden. All three are false paths. Check assertion glitches and independent release with skewed or stopped clocks. Verify the ready source domain and register the qualified signal before crossing if needed. CDC-9 recognizes `sync_reset` and `req_reset`. The three CDC-7 unknown resets are two debug bridge paths and one hidden path. Review remaining debug, DDR and hidden crossings against a matching baseline.
- **Exceptions and coverage.** CDC-6 reports 14 warnings and CDC-15 reports 12,006, including 9,504 rows mentioning native FIFOs. Core/HBM interactions use datapath-only max delays with hold ignored. Unconstrained samples include R1 reset and FIFO paths, including port 27 return data. Verify XPM constraints, skew and exception coverage. The five-path report limit prevents exhaustive review. Run verbose `check_timing`, `report_exceptions` and `report_methodology` on the routed checkpoint. Trace 35 unclocked pins to the two PCIe roots (34 + 1), 883 internal endpoints attributed to constant clocks (zero other missing max delays), and one unidentified pin needing a pulse-width check. HBM APB PCLK has zero reported pulse margin.
- **DRC and build warnings.** Default DRC found zero errors, 132 warnings and one advisory. Inspect all 130 R1 RAMB36E2 REQP-1773 warnings for active WEA[3:1] on narrow writes. Review the debug LUT, 2,372 nets without routable loads and pblock gap. Reconcile critical log warnings including skipped XDC modules, unmatched false paths, overwritten I/O constraints and unavailable debug probes. Document dispositions or fix and repeat the affected checks.

## Reproduce on the builder

On an existing builder with Vivado 2025.2, source hdk_setup.sh from a fresh checkout of c0671419010779e0ebcc136987ba2c8fd167b063. From this repository run [build_hbm32.sh](../../hardware/r1_cloud/build_hbm32.sh) with the HDK directory and a new evidence directory. The script runs the two-clock test with real XPM, checks the HDK control test for one write and three reads, passes H0 to both build phases, and stops at routed reports. The control test requires the HBM hierarchy. Review CDC, route, pulse width, DRC, clocks, timing exceptions, unconstrained endpoints and HBM locality before packaging. Check 100 MHz core, 250 MHz HBM and zero R1 DSPs.

For a new verified AFI on a dedicated board, use `R1_HBM32=1 bash hardware/r1_cloud/board.sh "$agfi" "$files"` with both weight files and constants.bin together. The host requires the base signature at 0x51c and 0x48424d32 at 0x520. Require status 0x2f, tokens 692 and 151649, mask 0xffffffff at 0x524 and all 32 counters at 0x540 through 0x5bc nonzero with sum 169,027,168. Capture per-port counts and separate upload, verify, core and host intervals for each fresh run. No board training time follows from this test.

### Reset and ready revision after the December 18 hold

Both variants previously combined the main and HBM reset requests before two asynchronous reset synchronizers. The [revised guard](../../hardware/r1_f2/hbm32_reset.svh) synchronizes each request into each destination independently and combines only local outputs. Each clock must still contribute 32 edges after synchronized release. The pinned cl_mem_hbm_wrapper registers its initialization result on i_clk_250m. The guard now registers the conjunction of that result and converter release on the same clock before hbm_cross samples it.

The [native test](../../hardware/r1_f2/test_native.sv) now checks main reset reassertion and a ready change between edges in addition to stopped HBM clock and HBM reset recovery. The revised Direct32 overlay passed the standalone XSim test with real XPM, mux 15, 32 ports, 256 bursts and 4,096 beats. The [full HDK control simulation](r1_hbm32/vivado_control.txt) also passed with converter release, one accepted write and four reads. Neither the routed four-reader checkpoint nor the parallel Direct32 build started on December 18 at 15:53 IST contains this revision. Both require independent review. This test cannot clear the routing hold. Rebuild and inspect CDC, timing, pulse width, exception coverage and RAM write enables with the expanded [audit](../../hardware/r1_cloud/audit.tcl) before releasing a revised image.
